from __future__ import annotations

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import get_settings
from models.schemas import UserProfile, UserProfileResult, UserSegment

from .base_agent import BaseAgent
import logging

# 配置日志输出格式和级别（默认是 WARNING，如果不设置 INFO 级别，logger.info 无法输出）
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


SYSTEM_PROMPT = """你是一名电商用户画像分析师。
请分析提供的行为数据，并仅返回一个 JSON 对象。



必需的 JSON 格式：
{
  "segments": ["new_user"|"active"|"high_value"|"price_sensitive"|"churn_risk"],
  "preferred_categories": ["category1", "category2"],
  "price_range": [min_price, max_price],
  "rfm_score": {"recency": 0-1, "frequency": 0-1, "monetary": 0-1},
  "real_time_tags": {"key": "value"}
}
"""



class UserProfileAgent(BaseAgent):
    def __init__(self):
        settings = get_settings()
        super().__init__(
            name="user_profile",
            timeout=settings.agent_timeout_user_profile,
        )
        self.llm = ChatOpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            temperature=0.3,
            max_tokens=1024,
        )
        self.feature_store: Any = None

    async def _execute(self, **kwargs: Any) -> UserProfileResult:
        user_id: str = kwargs["user_id"]
        context: dict = kwargs.get("context", {})

        behavior_data = await self._collect_behavior(user_id, context)

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(
                content=(
                    f"user_id: {user_id}\n"
                    f"behavior_data: {json.dumps(behavior_data, ensure_ascii=False)}"
                )
            ),
        ]
        response = await self.llm.ainvoke(messages)
        profile_data = self._parse_profile(user_id, response.content, behavior_data)

        return UserProfileResult(
            success=True,
            profile=profile_data,
            data={
                "raw_analysis": response.content,
                "behavior_data": behavior_data,
            },
            confidence=0.85,
        )

    async def _collect_behavior(self, user_id: str, context: dict) -> dict:
        """Collect behavior without injecting fake electronics defaults."""
        known_categories = self._as_str_list(context.get("preferred_categories"))
        known_segments = self._as_str_list(context.get("segments"))

        if self.feature_store:
            behavior = await self.feature_store.get_user_features(user_id)
            behavior["known_preferred_categories"] = known_categories
            behavior["known_segments"] = known_segments
            return behavior

        recent_views = self._as_str_list(context.get("recent_views"))
        if not recent_views:
            recent_views = known_categories
        str={
            "user_id": user_id,
            "known_preferred_categories": known_categories,
            "known_segments": known_segments,
            "recent_views": recent_views,
            "recent_purchases": self._as_str_list(context.get("recent_purchases")),
            "view_count_7d": context.get("view_count_7d", len(recent_views)),
            "purchase_count_30d": context.get("purchase_count_30d", 0),
            "avg_order_amount": context.get("avg_order_amount", 0.0),
            "active_hours": context.get("active_hours", []),
        }

        return {
            "user_id": user_id,
            "known_preferred_categories": known_categories,
            "known_segments": known_segments,
            "recent_views": recent_views,
            "recent_purchases": self._as_str_list(context.get("recent_purchases")),
            "view_count_7d": context.get("view_count_7d", len(recent_views)),
            "purchase_count_30d": context.get("purchase_count_30d", 0),
            "avg_order_amount": context.get("avg_order_amount", 0.0),
            "active_hours": context.get("active_hours", []),
        }

    def _parse_profile(
        self,
        user_id: str,
        raw: str,
        behavior_data: dict | None = None,
    ) -> UserProfile:
        behavior_data = behavior_data or {}
        try:
            cleaned = raw.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0]
            data = json.loads(cleaned)
        except (json.JSONDecodeError, IndexError):
            data = {}

        known_segments = self._as_str_list(behavior_data.get("known_segments"))
        raw_segments = data.get("segments") or known_segments or ["active"]
        segments = []
        for segment in raw_segments:
            try:
                segments.append(UserSegment(segment))
            except ValueError:
                continue

        price_range_raw = data.get("price_range", [0, 10000])
        price_range = (
            float(price_range_raw[0]),
            float(price_range_raw[1]) if len(price_range_raw) > 1 else 10000.0,
        )

        known_categories = self._as_str_list(
            behavior_data.get("known_preferred_categories")
        )
        generated_categories = self._as_str_list(data.get("preferred_categories"))
        preferred_categories = known_categories or generated_categories

        return UserProfile(
            user_id=user_id,
            segments=segments or [UserSegment.ACTIVE],
            preferred_categories=preferred_categories,
            price_range=price_range,
            recent_views=self._as_str_list(behavior_data.get("recent_views")),
            recent_purchases=self._as_str_list(behavior_data.get("recent_purchases")),
            rfm_score=data.get("rfm_score", {}),
            real_time_tags=data.get("real_time_tags", {}),
        )

    def _as_str_list(self, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, (str, int, float)):
            item = str(value)
            return [item] if item else []
        if isinstance(value, list):
            return [str(item) for item in value if str(item)]
        return []
