from __future__ import annotations

import asyncio
import hashlib
import json
import time
import uuid
from typing import Any

import structlog

from agents import (
    InventoryAgent,
    MarketingCopyAgent,
    ProductRecAgent,
    UserProfileAgent,
)
from models.schemas import (
    MarketingCopyResult,
    Product,
    ProductRecResult,
    RecommendationRequest,
    RecommendationResponse,
    UserProfile,
    UserProfileResult,
)
from services.ab_test import ABTestEngine
from services.database import (
    fetch_cached_homepage_recommendation,
    fetch_cached_marketing_copies,
    fetch_cached_user_profile,
    fetch_products_by_ids,
    fetch_user_profile_from_users,
    save_homepage_recommendation_cache,
    save_marketing_copies_cache,
    save_user_profile_cache,
)

logger = structlog.get_logger()

PROFILE_TTL_DAYS = 7
HOMEPAGE_CACHE_TTL_SECONDS = 30 * 60
HOMEPAGE_MAX_STALE_SECONDS = 24 * 60 * 60
MARKETING_COPY_TTL_DAYS = 14


class SupervisorOrchestrator:
    """Coordinates recommendation agents with cache-first homepage serving."""

    def __init__(self, ab_engine: ABTestEngine | None = None):
        self.user_profile_agent = UserProfileAgent()
        self.product_rec_agent = ProductRecAgent()
        self.marketing_copy_agent = MarketingCopyAgent()
        self.inventory_agent = InventoryAgent()
        self.ab_engine = ab_engine or ABTestEngine()
        self._refreshing_cache_keys: set[str] = set()

    async def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        request_id = str(uuid.uuid4())
        start = time.perf_counter()

        logger.info(
            "supervisor.start",
            request_id=request_id,
            user_id=request.user_id,
            scene=request.scene,
        )

        experiment = self.ab_engine.assign(request.user_id)
        cache_key = self._homepage_cache_key(request, experiment)

        profile_cache_fresh = True
        if self._homepage_cacheable(request):
            profile_cache_fresh = (
                await asyncio.to_thread(fetch_cached_user_profile, request.user_id)
            ) is not None

        if self._homepage_cacheable(request) and profile_cache_fresh:
            cached = await asyncio.to_thread(
                fetch_cached_homepage_recommendation,
                cache_key,
                allow_stale=True,
                max_stale_seconds=HOMEPAGE_MAX_STALE_SECONDS,
            )
            if cached:
                if cached.get("is_stale"):
                    self._schedule_cache_refresh(request, cache_key, experiment)
                return await self._response_from_homepage_cache(
                    request=request,
                    request_id=request_id,
                    start=start,
                    experiment=experiment,
                    cached=cached,
                )

        return await self._compute_recommendation(
            request=request,
            request_id=request_id,
            start=start,
            experiment=experiment,
            cache_key=cache_key if self._homepage_cacheable(request) else None,
        )

    async def _compute_recommendation(
        self,
        *,
        request: RecommendationRequest,
        request_id: str,
        start: float,
        experiment: dict[str, Any],
        cache_key: str | None,
    ) -> RecommendationResponse:
        use_llm_rerank = experiment.get("config", {}).get("rerank") == "llm"

        profile_result, rec_result = await asyncio.gather(
            self._load_user_profile(request),
            self.product_rec_agent.run(
                user_profile=None,
                num_items=request.num_items * 2,
            ),
        )

        user_profile: UserProfile | None = getattr(profile_result, "profile", None)
        raw_products: list[Product] = getattr(rec_result, "products", [])

        rerank_result = await self.product_rec_agent.run(
            user_profile=user_profile,
            num_items=request.num_items * 2,
            use_llm=use_llm_rerank,
        )

        ranked_products: list[Product] = getattr(rerank_result, "products", raw_products)
        inventory_result = await self.inventory_agent.run(
            products=ranked_products[: request.num_items * 2]
        )
        available_ids = set(getattr(inventory_result, "available_products", []))
        final_products = [p for p in ranked_products if p.product_id in available_ids]
        if not final_products:
            final_products = ranked_products[:request.num_items]
        final_products = final_products[:request.num_items]

        copy_result = await self._load_marketing_copies(user_profile, final_products)
        copies = getattr(copy_result, "copies", [])

        if cache_key:
            await asyncio.to_thread(
                save_homepage_recommendation_cache,
                cache_key=cache_key,
                user_id=request.user_id,
                scene=request.scene,
                num_items=request.num_items,
                experiment_group=experiment.get("group", "control"),
                product_ids=[product.product_id for product in final_products],
                marketing_copies=copies,
                ttl_seconds=HOMEPAGE_CACHE_TTL_SECONDS,
                profile_version=self._profile_version(user_profile),
            )

        total_latency = (time.perf_counter() - start) * 1000

        logger.info(
            "supervisor.complete",
            request_id=request_id,
            total_latency_ms=round(total_latency, 1),
            product_count=len(final_products),
            copy_count=len(copies),
        )

        return RecommendationResponse(
            request_id=request_id,
            user_id=request.user_id,
            products=final_products,
            marketing_copies=copies,
            experiment_group=experiment.get("group", "control"),
            agent_results={
                "user_profile": profile_result,
                "product_rec": rerank_result,
                "marketing_copy": copy_result,
                "inventory": inventory_result,
            },
            total_latency_ms=total_latency,
        )

    async def _response_from_homepage_cache(
        self,
        *,
        request: RecommendationRequest,
        request_id: str,
        start: float,
        experiment: dict[str, Any],
        cached: dict[str, Any],
    ) -> RecommendationResponse:
        products = await asyncio.to_thread(fetch_products_by_ids, cached.get("product_ids", []))
        products = products[: max(request.num_items * 2, request.num_items)]

        inventory_result = await self.inventory_agent.run(products=products)
        available_ids = set(getattr(inventory_result, "available_products", []))
        final_products = [p for p in products if p.product_id in available_ids]
        if not final_products:
            final_products = products[:request.num_items]
        final_products = final_products[:request.num_items]

        cached_copies = {
            item.get("product_id"): item.get("copy")
            for item in cached.get("marketing_copies", [])
            if item.get("product_id") and item.get("copy")
        }
        copies = [
            {"product_id": product.product_id, "copy": cached_copies[product.product_id]}
            for product in final_products
            if product.product_id in cached_copies
        ]

        source = "homepage_cache_stale" if cached.get("is_stale") else "homepage_cache"
        profile_result = UserProfileResult(
            success=True,
            profile=None,
            data={
                "cache_hit": True,
                "source": source,
                "profile_version": cached.get("profile_version", ""),
            },
            confidence=0.9,
        )
        rec_result = ProductRecResult(
            success=True,
            products=final_products,
            recall_strategy=source,
            data={
                "cache_hit": True,
                "recall_source": source,
                "cached_product_count": len(cached.get("product_ids", [])),
            },
            confidence=0.9,
        )
        copy_result = MarketingCopyResult(
            success=True,
            copies=copies,
            prompt_template_used="cached",
            data={"cache_hit": True, "copy_count": len(copies), "source": source},
            confidence=0.9,
        )

        total_latency = (time.perf_counter() - start) * 1000
        logger.info(
            "supervisor.cache_hit",
            request_id=request_id,
            total_latency_ms=round(total_latency, 1),
            stale=bool(cached.get("is_stale")),
            product_count=len(final_products),
        )

        return RecommendationResponse(
            request_id=request_id,
            user_id=request.user_id,
            products=final_products,
            marketing_copies=copies,
            experiment_group=experiment.get("group", "control"),
            agent_results={
                "user_profile": profile_result,
                "product_rec": rec_result,
                "marketing_copy": copy_result,
                "inventory": inventory_result,
            },
            total_latency_ms=total_latency,
        )

    async def _load_user_profile(self, request: RecommendationRequest) -> UserProfileResult:
        cached = await asyncio.to_thread(fetch_cached_user_profile, request.user_id)
        if cached:
            return UserProfileResult(
                success=True,
                profile=cached,
                data={"cache_hit": True, "ttl_days": PROFILE_TTL_DAYS},
                confidence=0.9,
            )

        result = await self.user_profile_agent.run(
            user_id=request.user_id,
            context=request.context,
        )
        profile: UserProfile | None = getattr(result, "profile", None)
        if profile:
            await asyncio.to_thread(
                save_user_profile_cache,
                profile,
                ttl_days=PROFILE_TTL_DAYS,
                context_hash=self._context_hash(request.context),
            )
            result.data = {**result.data, "cache_hit": False, "cached_for_days": PROFILE_TTL_DAYS}
            return result

        fallback = await asyncio.to_thread(fetch_user_profile_from_users, request.user_id)
        if fallback:
            await asyncio.to_thread(
                save_user_profile_cache,
                fallback,
                ttl_days=PROFILE_TTL_DAYS,
                context_hash=self._context_hash(request.context),
            )
            return UserProfileResult(
                success=True,
                profile=fallback,
                data={
                    "fallback": "users_table",
                    "cache_hit": False,
                    "cached_for_days": PROFILE_TTL_DAYS,
                },
                confidence=0.7,
            )
        return result

    async def _load_marketing_copies(
        self,
        user_profile: UserProfile | None,
        products: list[Product],
    ) -> MarketingCopyResult:
        if not products:
            return MarketingCopyResult(success=True, copies=[], confidence=1.0)

        template_key = self.marketing_copy_agent._select_template(user_profile).value
        product_ids = [product.product_id for product in products]
        cached = await asyncio.to_thread(
            fetch_cached_marketing_copies,
            template_key,
            product_ids,
        )

        missing_products = [product for product in products if product.product_id not in cached]
        generated_copies: list[dict[str, str]] = []
        generated_success = True
        if missing_products:
            generated_result = await self.marketing_copy_agent.run(
                user_profile=user_profile,
                products=missing_products,
            )
            generated_success = bool(getattr(generated_result, "success", False))
            generated_copies = getattr(generated_result, "copies", [])
            if generated_copies:
                await asyncio.to_thread(
                    save_marketing_copies_cache,
                    template_key,
                    generated_copies,
                    ttl_days=MARKETING_COPY_TTL_DAYS,
                )

        copy_by_id = {**cached}
        for item in generated_copies:
            product_id = item.get("product_id")
            copy = item.get("copy")
            if product_id and copy:
                copy_by_id[product_id] = copy

        copies = [
            {"product_id": product.product_id, "copy": copy_by_id[product.product_id]}
            for product in products
            if product.product_id in copy_by_id
        ]

        return MarketingCopyResult(
            success=generated_success,
            copies=copies,
            prompt_template_used=template_key,
            data={
                "cache_hit": len(cached),
                "generated": len(generated_copies),
                "ttl_days": MARKETING_COPY_TTL_DAYS,
            },
            confidence=0.9 if copies else 0.6,
        )

    def _schedule_cache_refresh(
        self,
        request: RecommendationRequest,
        cache_key: str,
        experiment: dict[str, Any],
    ) -> None:
        if cache_key in self._refreshing_cache_keys:
            return
        self._refreshing_cache_keys.add(cache_key)
        asyncio.create_task(self._refresh_cache(request, cache_key, experiment))

    async def _refresh_cache(
        self,
        request: RecommendationRequest,
        cache_key: str,
        experiment: dict[str, Any],
    ) -> None:
        try:
            await self._compute_recommendation(
                request=request,
                request_id=str(uuid.uuid4()),
                start=time.perf_counter(),
                experiment=experiment,
                cache_key=cache_key,
            )
        except Exception as exc:
            logger.warning("supervisor.cache_refresh_failed", cache_key=cache_key, error=str(exc))
        finally:
            self._refreshing_cache_keys.discard(cache_key)

    def _homepage_cacheable(self, request: RecommendationRequest) -> bool:
        return request.scene == "homepage" and request.num_items > 0

    def _homepage_cache_key(
        self,
        request: RecommendationRequest,
        experiment: dict[str, Any],
    ) -> str:
        payload = {
            "user_id": request.user_id,
            "scene": request.scene,
            "num_items": request.num_items,
            "experiment_group": experiment.get("group", "control"),
            "context": request.context,
        }
        return f"homepage:{self._hash_json(payload)}"

    def _context_hash(self, context: dict[str, Any]) -> str:
        return self._hash_json(context)

    def _profile_version(self, profile: UserProfile | None) -> str:
        if not profile:
            return ""
        return self._hash_json(profile.model_dump(mode="json"))

    def _hash_json(self, value: Any) -> str:
        raw = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
