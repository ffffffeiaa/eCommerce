"""
Inventory decision agent.

Inventory checks now read the MySQL inventory table in batches.
"""

from __future__ import annotations

import asyncio
from typing import Any

from models.schemas import InventoryResult, Product
from services.database import fetch_inventory_by_product_ids

from .base_agent import BaseAgent

SAFETY_STOCK_THRESHOLD = 50
LOW_STOCK_THRESHOLD = 100
HOT_ITEM_PURCHASE_LIMIT = 2


class InventoryAgent(BaseAgent):
    def __init__(self):
        from config import get_settings

        settings = get_settings()
        super().__init__(
            name="inventory",
            timeout=settings.agent_timeout_inventory,
        )

    async def _execute(self, **kwargs: Any) -> InventoryResult:
        products: list[Product] = kwargs.get("products", [])
        inventory_by_id = await asyncio.to_thread(
            fetch_inventory_by_product_ids,
            [product.product_id for product in products],
        )

        available = []
        low_stock_alerts = []
        purchase_limits: dict[str, int] = {}

        for product in products:
            inventory = inventory_by_id.get(product.product_id, {})
            stock = int(inventory.get("available_stock", product.stock))
            safety_threshold = int(inventory.get("safety_stock", SAFETY_STOCK_THRESHOLD))
            low_stock_threshold = int(
                inventory.get("low_stock_threshold", LOW_STOCK_THRESHOLD)
            )

            if stock <= 0:
                continue

            available.append(product.product_id)

            if stock <= safety_threshold:
                low_stock_alerts.append(
                    {
                        "product_id": product.product_id,
                        "name": product.name,
                        "current_stock": stock,
                        "level": "critical",
                        "action": "urgent_restock",
                    }
                )
            elif stock <= low_stock_threshold:
                low_stock_alerts.append(
                    {
                        "product_id": product.product_id,
                        "name": product.name,
                        "current_stock": stock,
                        "level": "warning",
                        "action": "plan_restock",
                    }
                )

            db_limit = inventory.get("purchase_limit")
            limit = (
                int(db_limit)
                if db_limit is not None
                else self._calc_purchase_limit(product, stock)
            )
            if limit is not None:
                purchase_limits[product.product_id] = limit

        return InventoryResult(
            success=True,
            available_products=available,
            low_stock_alerts=low_stock_alerts,
            purchase_limits=purchase_limits,
            data={
                "total_checked": len(products),
                "available_count": len(available),
                "alert_count": len(low_stock_alerts),
                "inventory_source": "mysql",
            },
            confidence=0.95,
        )

    def _calc_purchase_limit(self, product: Product, stock: int) -> int | None:
        is_hot = "新品" in product.tags or "旗舰" in product.tags
        if stock <= SAFETY_STOCK_THRESHOLD:
            return 1
        if stock <= LOW_STOCK_THRESHOLD and is_hot:
            return HOT_ITEM_PURCHASE_LIMIT
        if is_hot and stock <= 300:
            return 3
        return None
