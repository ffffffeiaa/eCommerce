from __future__ import annotations

import asyncio
import hashlib
import json
import time
import uuid
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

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

PROFILE_TTL_DAYS = 7
HOMEPAGE_CACHE_TTL_SECONDS = 30 * 60
HOMEPAGE_MAX_STALE_SECONDS = 24 * 60 * 60
MARKETING_COPY_TTL_DAYS = 14


class PipelineState(TypedDict, total=False):
    request_id: str
    user_id: str
    scene: str
    num_items: int
    page: int
    category: str | None
    query: str | None
    exclude_ids: list[str]
    context: dict[str, Any]
    experiment_group: str
    experiment_config: dict[str, Any]

    cache_key: str
    homepage_cacheable: bool
    profile_cache_fresh: bool
    cached_homepage: dict[str, Any] | None
    cache_hit: bool
    cache_source: str

    user_profile: UserProfile | None
    raw_products: list[Product]
    ranked_products: list[Product]
    final_products: list[Product]
    marketing_copies: list[dict[str, str]]

    agent_results: dict[str, Any]
    total_latency_ms: float
    _start_time: float


user_profile_agent = UserProfileAgent()
product_rec_agent = ProductRecAgent()
marketing_copy_agent = MarketingCopyAgent()
inventory_agent = InventoryAgent()
_ab_engine = ABTestEngine()


async def init_node(state: PipelineState) -> PipelineState:
    state["request_id"] = state.get("request_id") or str(uuid.uuid4())
    state["_start_time"] = time.perf_counter()
    state["agent_results"] = {}

    exp = _ab_engine.assign(state["user_id"])
    state["experiment_group"] = exp.get("group", "control")
    state["experiment_config"] = exp.get("config", {})
    state["homepage_cacheable"] = (
        state.get("scene", "homepage") == "homepage"
        and int(state.get("num_items", 10)) > 0
    )
    state["cache_key"] = _homepage_cache_key(state)
    state["cached_homepage"] = None
    state["cache_hit"] = False

    if state["homepage_cacheable"]:
        profile = await asyncio.to_thread(fetch_cached_user_profile, state["user_id"])
        state["profile_cache_fresh"] = profile is not None
        if profile is not None:
            cached = await asyncio.to_thread(
                fetch_cached_homepage_recommendation,
                state["cache_key"],
                allow_stale=True,
                max_stale_seconds=HOMEPAGE_MAX_STALE_SECONDS,
            )
            if cached:
                state["cached_homepage"] = cached
                state["cache_hit"] = True
    else:
        state["profile_cache_fresh"] = False

    return state


def route_after_init(state: PipelineState) -> str:
    return "serve_cache" if state.get("cached_homepage") else "compute"


async def serve_cache_node(state: PipelineState) -> PipelineState:
    cached = state.get("cached_homepage") or {}
    products = await asyncio.to_thread(fetch_products_by_ids, cached.get("product_ids", []))
    products = products[: max(int(state.get("num_items", 10)) * 2, int(state.get("num_items", 10)))]

    inventory_result = await inventory_agent.run(products=products)
    available_ids = set(getattr(inventory_result, "available_products", []))
    final_products = [p for p in products if p.product_id in available_ids]
    if not final_products:
        final_products = products[: int(state.get("num_items", 10))]
    final_products = final_products[: int(state.get("num_items", 10))]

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
    state["cache_source"] = source
    state["final_products"] = final_products
    state["marketing_copies"] = copies
    state["agent_results"] = {
        "user_profile": UserProfileResult(
            success=True,
            profile=None,
            data={
                "cache_hit": True,
                "source": source,
                "profile_version": cached.get("profile_version", ""),
            },
            confidence=0.9,
        ),
        "product_rec": ProductRecResult(
            success=True,
            products=final_products,
            recall_strategy=source,
            data={
                "cache_hit": True,
                "recall_source": source,
                "cached_product_count": len(cached.get("product_ids", [])),
            },
            confidence=0.9,
        ),
        "marketing_copy": MarketingCopyResult(
            success=True,
            copies=copies,
            prompt_template_used="cached",
            data={"cache_hit": True, "copy_count": len(copies), "source": source},
            confidence=0.9,
        ),
        "inventory": inventory_result,
    }
    return state


async def user_profile_node(state: PipelineState) -> PipelineState:
    cached = await asyncio.to_thread(fetch_cached_user_profile, state["user_id"])
    if cached:
        result = UserProfileResult(
            success=True,
            profile=cached,
            data={"cache_hit": True, "ttl_days": PROFILE_TTL_DAYS},
            confidence=0.9,
        )
        state["user_profile"] = cached
        state["agent_results"]["user_profile"] = result
        return state

    result = await user_profile_agent.run(
        user_id=state["user_id"],
        context=state.get("context", {}),
    )
    profile: UserProfile | None = getattr(result, "profile", None)
    if profile:
        await asyncio.to_thread(
            save_user_profile_cache,
            profile,
            ttl_days=PROFILE_TTL_DAYS,
            context_hash=_hash_json(state.get("context", {})),
        )
        result.data = {
            **result.data,
            "cache_hit": False,
            "cached_for_days": PROFILE_TTL_DAYS,
        }
        state["user_profile"] = profile
        state["agent_results"]["user_profile"] = result
        return state

    fallback = await asyncio.to_thread(fetch_user_profile_from_users, state["user_id"])
    if fallback:
        await asyncio.to_thread(
            save_user_profile_cache,
            fallback,
            ttl_days=PROFILE_TTL_DAYS,
            context_hash=_hash_json(state.get("context", {})),
        )
        result = UserProfileResult(
            success=True,
            profile=fallback,
            data={
                "fallback": "users_table",
                "cache_hit": False,
                "cached_for_days": PROFILE_TTL_DAYS,
            },
            confidence=0.7,
        )
        state["user_profile"] = fallback
        state["agent_results"]["user_profile"] = result
        return state

    state["user_profile"] = None
    state["agent_results"]["user_profile"] = result
    return state


async def product_recall_node(state: PipelineState) -> PipelineState:
    result = await product_rec_agent.run(
        user_profile=None,
        num_items=int(state.get("num_items", 10)) * 2,
        page=state.get("page", 1),
        category=state.get("category"),
        query=state.get("query"),
        exclude_ids=state.get("exclude_ids", []),
    )
    state["raw_products"] = getattr(result, "products", [])
    state["agent_results"]["product_recall"] = result
    return state


async def parallel_phase1(state: PipelineState) -> PipelineState:
    profile_state, recall_state = await asyncio.gather(
        user_profile_node(dict(state)),
        product_recall_node(dict(state)),
    )
    state.update(profile_state)
    state.update(recall_state)
    return state


async def rerank_node(state: PipelineState) -> PipelineState:
    use_llm = state.get("experiment_config", {}).get("rerank") == "llm"
    result = await product_rec_agent.run(
        user_profile=state.get("user_profile"),
        num_items=int(state.get("num_items", 10)) * 2,
        page=state.get("page", 1),
        category=state.get("category"),
        query=state.get("query"),
        exclude_ids=state.get("exclude_ids", []),
        use_llm=use_llm,
    )
    state["ranked_products"] = getattr(result, "products", state.get("raw_products", []))
    state["agent_results"]["product_rec"] = result
    return state


async def inventory_node(state: PipelineState) -> PipelineState:
    products = state.get("ranked_products", [])[: int(state.get("num_items", 10)) * 2]
    result = await inventory_agent.run(products=products)
    state["agent_results"]["inventory"] = result
    available_ids = set(getattr(result, "available_products", []))
    ranked = state.get("ranked_products", [])
    final = [p for p in ranked if p.product_id in available_ids]
    if not final:
        final = ranked
    state["final_products"] = final[: int(state.get("num_items", 10))]
    return state


async def marketing_copy_node(state: PipelineState) -> PipelineState:
    products = state.get("final_products", [])
    if not products:
        result = MarketingCopyResult(success=True, copies=[], confidence=1.0)
        state["marketing_copies"] = []
        state["agent_results"]["marketing_copy"] = result
        return state

    user_profile = state.get("user_profile")
    template_key = marketing_copy_agent._select_template(user_profile).value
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
        generated_result = await marketing_copy_agent.run(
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
    result = MarketingCopyResult(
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
    state["marketing_copies"] = copies
    state["agent_results"]["marketing_copy"] = result
    return state


async def save_cache_node(state: PipelineState) -> PipelineState:
    if state.get("homepage_cacheable") and state.get("cache_key"):
        await asyncio.to_thread(
            save_homepage_recommendation_cache,
            cache_key=state["cache_key"],
            user_id=state["user_id"],
            scene=state.get("scene", "homepage"),
            num_items=int(state.get("num_items", 10)),
            experiment_group=state.get("experiment_group", "control"),
            product_ids=[product.product_id for product in state.get("final_products", [])],
            marketing_copies=state.get("marketing_copies", []),
            ttl_seconds=HOMEPAGE_CACHE_TTL_SECONDS,
            profile_version=_profile_version(state.get("user_profile")),
        )
    return state


async def aggregate_node(state: PipelineState) -> PipelineState:
    state["total_latency_ms"] = (time.perf_counter() - state.get("_start_time", 0)) * 1000
    return state


def build_recommendation_graph(ab_engine: ABTestEngine | None = None):
    """Build the production LangGraph recommendation pipeline."""
    global _ab_engine
    if ab_engine is not None:
        _ab_engine = ab_engine

    graph = StateGraph(PipelineState)
    graph.add_node("init", init_node)
    graph.add_node("serve_cache", serve_cache_node)
    graph.add_node("parallel_phase1", parallel_phase1)
    graph.add_node("rerank", rerank_node)
    graph.add_node("inventory", inventory_node)
    graph.add_node("marketing_copy", marketing_copy_node)
    graph.add_node("save_cache", save_cache_node)
    graph.add_node("aggregate", aggregate_node)

    graph.set_entry_point("init")
    graph.add_conditional_edges(
        "init",
        route_after_init,
        {
            "serve_cache": "serve_cache",
            "compute": "parallel_phase1",
        },
    )
    graph.add_edge("serve_cache", "aggregate")
    graph.add_edge("parallel_phase1", "rerank")
    graph.add_edge("rerank", "inventory")
    graph.add_edge("inventory", "marketing_copy")
    graph.add_edge("marketing_copy", "save_cache")
    graph.add_edge("save_cache", "aggregate")
    graph.add_edge("aggregate", END)
    return graph.compile()


def _homepage_cache_key(state: PipelineState) -> str:
    payload = {
        "user_id": state["user_id"],
        "scene": state.get("scene", "homepage"),
        "num_items": int(state.get("num_items", 10)),
        "page": int(state.get("page", 1)),
        "category": state.get("category"),
        "query": state.get("query"),
        "experiment_group": state.get("experiment_group", "control"),
        "context": state.get("context", {}),
    }
    return f"homepage:{_hash_json(payload)}"


def _profile_version(profile: UserProfile | None) -> str:
    if not profile:
        return ""
    return _hash_json(profile.model_dump(mode="json"))


def _hash_json(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
