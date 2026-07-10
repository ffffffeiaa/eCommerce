"""
Product recommendation agent.

Recall now reads products from MySQL instead of the old in-code MOCK_PRODUCTS list.
The second phase still uses the configured LLM to rerank recalled candidates.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import get_settings
from models.schemas import Product, ProductRecResult, UserProfile
from services.database import fetch_products

from .base_agent import BaseAgent

RERANK_PROMPT = """你是电商推荐排序专家。请根据用户画像和候选商品，选出最适合的 {num_items} 个商品。

用户画像:
{user_profile}

候选商品:
{candidates}

排序原则:
1. 用户偏好类目优先
2. 价格在用户可接受范围内优先
3. 保证类目多样性
4. 新品、旗舰、高分商品适当加权

请只输出商品 ID 的 JSON 数组，按推荐优先级排序:
["product_id_1", "product_id_2", ...]
"""


class ProductRecAgent(BaseAgent):
    def __init__(self):
        settings = get_settings()
        super().__init__(
            name="product_rec",
            timeout=settings.agent_timeout_product_rec,
        )
        self.llm = ChatOpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            temperature=0.3,
            max_tokens=512,
        )

    async def _execute(self, **kwargs: Any) -> ProductRecResult:
        user_profile: UserProfile | None = kwargs.get("user_profile")
        num_items: int = kwargs.get("num_items", 10)
        page: int = kwargs.get("page", 1)
        category: str | None = kwargs.get("category")
        query: str | None = kwargs.get("query")
        exclude_ids: list[str] | None = kwargs.get("exclude_ids")
        use_llm: bool = kwargs.get("use_llm", True)

        offset = (page - 1) * num_items
        candidates = await self._recall(user_profile, num_items * 3, offset, category, query, exclude_ids)
        if not candidates:
            return ProductRecResult(
                success=True,
                products=[],
                recall_strategy="mysql_products",
                data={"candidate_count": 0, "reranked": 0, "recall_source": "mysql"},
                confidence=0.0,
            )

        if use_llm and user_profile:
            ranked_ids = await self._rerank(user_profile, candidates, num_items)
            rerank_mode = "llm"
        else:
            ranked_ids = self._rule_rerank(user_profile, candidates, num_items)
            rerank_mode = "rule"

        id_to_product = {p.product_id: p for p in candidates}
        final_products: list[Product] = []
        for pid in ranked_ids:
            if pid in id_to_product:
                final_products.append(id_to_product[pid])

        if len(final_products) < num_items:
            selected_ids = {p.product_id for p in final_products}
            for product in candidates:
                if product.product_id not in selected_ids:
                    final_products.append(product)
                    if len(final_products) >= num_items:
                        break

        # Scattering Mechanism ("打散机制"): interleave products from different categories
        scattered_products = self._scatter_products(final_products)

        return ProductRecResult(
            success=True,
            products=scattered_products[:num_items],
            recall_strategy=f"mysql_products+{rerank_mode}_rerank_scattered",
            data={
                "candidate_count": len(candidates),
                "reranked": len(ranked_ids),
                "recall_source": "mysql",
                "rerank_mode": rerank_mode,
            },
            confidence=0.8,
        )

    def _scatter_products(self, products: list[Product]) -> list[Product]:
        """Interleave products from different categories to ensure diversity."""
        category_map = {}
        for p in products:
            category_map.setdefault(p.category, []).append(p)
        
        scattered = []
        while any(category_map.values()):
            for category in list(category_map.keys()):
                if category_map[category]:
                    scattered.append(category_map[category].pop(0))
        return scattered

    async def _recall(
        self, profile: UserProfile | None, limit: int, offset: int, category: str | None, query: str | None, exclude_ids: list[str] | None = None
    ) -> list[Product]:
        preferred_categories = profile.preferred_categories if profile else []
        return await asyncio.to_thread(fetch_products, limit, offset, preferred_categories, category, query, exclude_ids)

    def _rule_rerank(
        self, profile: UserProfile | None, candidates: list[Product], num_items: int
    ) -> list[str]:
        if not profile:
            return [p.product_id for p in candidates[:num_items]]

        preferred_categories = set(profile.preferred_categories)
        price_min, price_max = profile.price_range

        def score(product: Product) -> tuple[float, float, str]:
            preference_boost = 1.0 if product.category in preferred_categories else 0.0
            price_boost = 0.4 if price_min <= product.price <= price_max else 0.0
            stock_boost = min(product.stock, 500) / 5000.0
            total = product.score + preference_boost + price_boost + stock_boost
            return (total, product.score, product.product_id)

        ranked = sorted(candidates, key=score, reverse=True)
        return [p.product_id for p in ranked[:num_items]]

    async def _rerank(
        self, profile: UserProfile | None, candidates: list[Product], num_items: int
    ) -> list[str]:
        if not profile:
            return [p.product_id for p in candidates[:num_items]]

        profile_summary = {
            "segments": [s.value for s in profile.segments],
            "preferred_categories": profile.preferred_categories,
            "price_range": list(profile.price_range),
        }
        candidate_summary = [
            {
                "id": p.product_id,
                "name": p.name,
                "category": p.category,
                "price": p.price,
                "stock": p.stock,
                "score": p.score,
                "tags": p.tags,
            }
            for p in candidates
        ]
        prompt = RERANK_PROMPT.format(
            num_items=num_items,
            user_profile=json.dumps(profile_summary, ensure_ascii=False),
            candidates=json.dumps(candidate_summary, ensure_ascii=False),
        )
        messages = [
            SystemMessage(content="你是电商推荐排序专家。"),
            HumanMessage(content=prompt),
        ]
        response = await self.llm.ainvoke(messages)

        try:
            raw = response.content.strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [str(item) for item in parsed]
        except (json.JSONDecodeError, IndexError):
            pass

        return [p.product_id for p in candidates[:num_items]]
