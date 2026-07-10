from __future__ import annotations

import json
from datetime import datetime, timedelta
from decimal import Decimal
from functools import lru_cache
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config import get_settings
from models.schemas import Product, UserProfile, UserSegment


@lru_cache
def get_engine() -> Engine:
    settings = get_settings()

    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        future=True,
    )


@lru_cache
def ensure_cache_tables() -> None:
    """Create cache tables lazily so existing deployments keep working."""
    statements = [
        """
        CREATE TABLE IF NOT EXISTS user_profile_cache (
          user_id VARCHAR(64) PRIMARY KEY,
          profile_json TEXT NOT NULL,
          context_hash VARCHAR(64) NOT NULL DEFAULT '',
          generated_at DATETIME NOT NULL,
          expires_at DATETIME NOT NULL,
          updated_at DATETIME NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS homepage_recommendation_cache (
          cache_key VARCHAR(255) PRIMARY KEY,
          user_id VARCHAR(64) NOT NULL,
          scene VARCHAR(64) NOT NULL,
          num_items INT NOT NULL,
          experiment_group VARCHAR(64) NOT NULL,
          product_ids_json TEXT NOT NULL,
          marketing_copies_json TEXT NOT NULL,
          profile_version VARCHAR(64) NOT NULL DEFAULT '',
          generated_at DATETIME NOT NULL,
          expires_at DATETIME NOT NULL,
          updated_at DATETIME NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS marketing_copy_cache (
          cache_key VARCHAR(255) PRIMARY KEY,
          product_id VARCHAR(64) NOT NULL,
          template_key VARCHAR(64) NOT NULL,
          copy_text TEXT NOT NULL,
          generated_at DATETIME NOT NULL,
          expires_at DATETIME NOT NULL,
          updated_at DATETIME NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS user_recommendation_pool (
          user_id VARCHAR(64) PRIMARY KEY,
          pool_json TEXT NOT NULL,
          seen_json TEXT NOT NULL,
          consumed_count INT NOT NULL DEFAULT 0,
          updated_at DATETIME NOT NULL
        )
        """,
    ]
    with get_engine().begin() as conn:
        for statement in statements:
            conn.execute(text(statement))


def fetch_products_by_ids(product_ids: list[str]) -> list[Product]:
    """Fetch active products by id while preserving input order."""
    product_ids = list(dict.fromkeys(pid for pid in product_ids if pid))
    if not product_ids:
        return []

    params = {f"pid_{idx}": pid for idx, pid in enumerate(product_ids)}
    placeholders = ", ".join(f":{key}" for key in params)
    sql = text(
        f"""
        SELECT
          p.product_id,
          p.name,
          p.category,
          p.price,
          p.description,
          p.brand,
          p.seller_id,
          COALESCE(i.available_stock, p.stock) AS stock,
          p.tags,
          p.score,
          p.image_url
        FROM products p
        LEFT JOIN inventory i ON i.product_id = p.product_id
        WHERE p.is_active = TRUE
          AND p.product_id IN ({placeholders})
        """
    )

    with get_engine().connect() as conn:
        rows = conn.execute(sql, params).mappings().all()

    by_id = {row["product_id"]: _row_to_product(row) for row in rows}
    return [by_id[pid] for pid in product_ids if pid in by_id]




def fetch_products(
    limit: int,
    offset: int = 0,
    preferred_categories: list[str] | None = None,
    category: str | None = None,
    query: str | None = None,
    exclude_ids: list[str] | None = None,
) -> list[Product]:
    """Fetch active products from MySQL for recommendation recall."""
    # When using exclude_ids, limit might need to be higher, but we allow 100 for pool refill
    limit = max(1, min(int(limit), 100))
    offset = max(0, int(offset))
    preferred_categories = [c for c in (preferred_categories or []) if c]
    exclude_ids = [str(pid) for pid in (exclude_ids or []) if pid]

    params: dict[str, Any] = {"limit": limit, "offset": offset}
    order_parts: list[str] = []
    where_clauses: list[str] = ["p.is_active = TRUE"]

    if category:
        category_map = {
            "electronics": ["手机", "家电", "电脑", "摄影", "平板", "显示器", "智能家居", "外设", "耳机", "游戏机", "配件", "笔记本"],
            "clothing": ["服饰", "箱包", "穿戴", "配饰", "鞋靴", "运动"],
            "food": ["食品", "生鲜"],
            "home": ["家居", "百货", "厨电", "图书", "文具", "玩具", "宠物", "文娱"],
            "beauty": ["美妆", "个护", "健康", "母婴"]
        }
        mapped_cats = category_map.get(category, [category])
        
        cat_params = []
        for i, cat in enumerate(mapped_cats):
            k = f"cat_match_{i}"
            params[k] = cat
            cat_params.append(f":{k}")
            
        where_clauses.append(f"p.category IN ({', '.join(cat_params)})")

    if query:
        params["query"] = f"%{query}%"
        where_clauses.append("(p.name LIKE :query OR p.description LIKE :query)")

    if exclude_ids:
        exclude_params = []
        for idx, ex_id in enumerate(exclude_ids):
            key = f"ex_{idx}"
            params[key] = ex_id
            exclude_params.append(f":{key}")
        where_clauses.append(f"p.product_id NOT IN ({', '.join(exclude_params)})")

    if preferred_categories:
        category_params = []
        for idx, pref_category in enumerate(preferred_categories):
            key = f"pref_category_{idx}"
            params[key] = pref_category
            category_params.append(f":{key}")
        order_parts.append(
            f"CASE WHEN p.category IN ({', '.join(category_params)}) THEN 0 ELSE 1 END"
        )

    order_parts.extend(
        [
            "COALESCE(i.available_stock, p.stock) > 0 DESC",
            "p.score DESC",
            "p.updated_at DESC",
        ]
    )

    where_sql = " AND ".join(where_clauses)

    sql = text(
        f"""
        SELECT
          p.product_id,
          p.name,
          p.category,
          p.price,
          p.description,
          p.brand,
          p.seller_id,
          COALESCE(i.available_stock, p.stock) AS stock,
          p.tags,
          p.score,
          p.image_url
        FROM products p
        LEFT JOIN inventory i ON i.product_id = p.product_id
        WHERE {where_sql}
        ORDER BY {', '.join(order_parts)}
        LIMIT :limit OFFSET :offset
        """
    )

    with get_engine().connect() as conn:
        rows = conn.execute(sql, params).mappings().all()

    return [_row_to_product(row) for row in rows]


def fetch_user_profile_from_users(user_id: str) -> UserProfile | None:
    """Read the persisted profile fields already present on the users table."""
    sql = text(
        """
        SELECT
          user_id,
          age,
          gender,
          city,
          segments,
          preferred_categories,
          price_min,
          price_max,
          recent_views,
          recent_purchases,
          rfm_score,
          real_time_tags
        FROM users
        WHERE user_id = :user_id
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"user_id": user_id}).mappings().first()
    return _row_to_user_profile(row) if row else None


def fetch_cached_user_profile(user_id: str) -> UserProfile | None:
    ensure_cache_tables()
    sql = text(
        """
        SELECT profile_json, expires_at
        FROM user_profile_cache
        WHERE user_id = :user_id
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"user_id": user_id}).mappings().first()
    if not row:
        return None

    expires_at = _parse_datetime(row["expires_at"])
    if not expires_at or expires_at <= _utcnow():
        return None

    data = _json_dict(row["profile_json"])
    return UserProfile.model_validate(data) if data else None


def save_user_profile_cache(
    profile: UserProfile,
    *,
    ttl_days: int = 7,
    context_hash: str = "",
) -> None:
    ensure_cache_tables()
    now = _utcnow()
    params = {
        "user_id": profile.user_id,
        "profile_json": _json_dumps(profile.model_dump(mode="json")),
        "context_hash": context_hash,
        "generated_at": now,
        "expires_at": now + timedelta(days=ttl_days),
        "updated_at": now,
    }
    with get_engine().begin() as conn:
        result = conn.execute(
            text(
                """
                UPDATE user_profile_cache
                SET profile_json = :profile_json,
                    context_hash = :context_hash,
                    generated_at = :generated_at,
                    expires_at = :expires_at,
                    updated_at = :updated_at
                WHERE user_id = :user_id
                """
            ),
            params,
        )
        if result.rowcount == 0:
            conn.execute(
                text(
                    """
                    INSERT INTO user_profile_cache (
                      user_id, profile_json, context_hash, generated_at, expires_at, updated_at
                    ) VALUES (
                      :user_id, :profile_json, :context_hash, :generated_at, :expires_at, :updated_at
                    )
                    """
                ),
                params,
            )


def get_user_pool(user_id: str) -> dict[str, Any]:
    ensure_cache_tables()
    sql = text(
        """
        SELECT pool_json, seen_json, consumed_count
        FROM user_recommendation_pool
        WHERE user_id = :user_id
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"user_id": user_id}).mappings().first()
    
    if not row:
        return {"pool": [], "seen": [], "consumed_count": 0}
        
    return {
        "pool": _json_list_of_dicts(row["pool_json"]),
        "seen": _json_list(row["seen_json"]),
        "consumed_count": int(row["consumed_count"])
    }

def save_user_pool(user_id: str, pool: list[dict[str, str]], seen: list[str], consumed_count: int) -> None:
    ensure_cache_tables()
    now = _utcnow()
    params = {
        "user_id": user_id,
        "pool_json": _json_dumps(pool),
        "seen_json": _json_dumps(seen),
        "consumed_count": consumed_count,
        "updated_at": now
    }
    with get_engine().begin() as conn:
        result = conn.execute(
            text(
                """
                UPDATE user_recommendation_pool
                SET pool_json = :pool_json,
                    seen_json = :seen_json,
                    consumed_count = :consumed_count,
                    updated_at = :updated_at
                WHERE user_id = :user_id
                """
            ),
            params
        )
        if result.rowcount == 0:
            conn.execute(
                text(
                    """
                    INSERT INTO user_recommendation_pool (
                      user_id, pool_json, seen_json, consumed_count, updated_at
                    ) VALUES (
                      :user_id, :pool_json, :seen_json, :consumed_count, :updated_at
                    )
                    """
                ),
                params
            )

def fetch_cached_homepage_recommendation(
    cache_key: str,
    *,
    allow_stale: bool = False,
    max_stale_seconds: int = 86400,
) -> dict[str, Any] | None:
    ensure_cache_tables()
    sql = text(
        """
        SELECT
          cache_key,
          user_id,
          scene,
          num_items,
          experiment_group,
          product_ids_json,
          marketing_copies_json,
          profile_version,
          generated_at,
          expires_at
        FROM homepage_recommendation_cache
        WHERE cache_key = :cache_key
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"cache_key": cache_key}).mappings().first()
    if not row:
        return None

    now = _utcnow()
    generated_at = _parse_datetime(row["generated_at"])
    expires_at = _parse_datetime(row["expires_at"])
    is_stale = bool(expires_at and expires_at <= now)
    if is_stale and not allow_stale:
        return None
    if is_stale and generated_at:
        stale_age = (now - generated_at).total_seconds()
        if stale_age > max_stale_seconds:
            return None

    return {
        "cache_key": row["cache_key"],
        "user_id": row["user_id"],
        "scene": row["scene"],
        "num_items": int(row["num_items"]),
        "experiment_group": row["experiment_group"],
        "product_ids": _json_list(row["product_ids_json"]),
        "marketing_copies": _json_list_of_dicts(row["marketing_copies_json"]),
        "profile_version": row["profile_version"] or "",
        "generated_at": generated_at,
        "expires_at": expires_at,
        "is_stale": is_stale,
    }


def save_homepage_recommendation_cache(
    *,
    cache_key: str,
    user_id: str,
    scene: str,
    num_items: int,
    experiment_group: str,
    product_ids: list[str],
    marketing_copies: list[dict[str, str]],
    ttl_seconds: int = 1800,
    profile_version: str = "",
) -> None:
    ensure_cache_tables()
    now = _utcnow()
    params = {
        "cache_key": cache_key,
        "user_id": user_id,
        "scene": scene,
        "num_items": num_items,
        "experiment_group": experiment_group,
        "product_ids_json": _json_dumps(product_ids),
        "marketing_copies_json": _json_dumps(marketing_copies),
        "profile_version": profile_version,
        "generated_at": now,
        "expires_at": now + timedelta(seconds=ttl_seconds),
        "updated_at": now,
    }
    with get_engine().begin() as conn:
        result = conn.execute(
            text(
                """
                UPDATE homepage_recommendation_cache
                SET product_ids_json = :product_ids_json,
                    marketing_copies_json = :marketing_copies_json,
                    profile_version = :profile_version,
                    generated_at = :generated_at,
                    expires_at = :expires_at,
                    updated_at = :updated_at
                WHERE cache_key = :cache_key
                """
            ),
            params,
        )
        if result.rowcount == 0:
            conn.execute(
                text(
                    """
                    INSERT INTO homepage_recommendation_cache (
                      cache_key, user_id, scene, num_items, experiment_group,
                      product_ids_json, marketing_copies_json, profile_version,
                      generated_at, expires_at, updated_at
                    ) VALUES (
                      :cache_key, :user_id, :scene, :num_items, :experiment_group,
                      :product_ids_json, :marketing_copies_json, :profile_version,
                      :generated_at, :expires_at, :updated_at
                    )
                    """
                ),
                params,
            )


def fetch_cached_marketing_copies(
    template_key: str,
    product_ids: list[str],
) -> dict[str, str]:
    ensure_cache_tables()
    product_ids = list(dict.fromkeys(pid for pid in product_ids if pid))
    if not product_ids:
        return {}

    params: dict[str, Any] = {"template_key": template_key}
    cache_keys = []
    for idx, product_id in enumerate(product_ids):
        cache_key = f"copy:{template_key}:{product_id}"
        cache_keys.append(cache_key)
        params[f"key_{idx}"] = cache_key

    placeholders = ", ".join(f":key_{idx}" for idx in range(len(cache_keys)))
    sql = text(
        f"""
        SELECT product_id, copy_text, expires_at
        FROM marketing_copy_cache
        WHERE template_key = :template_key
          AND cache_key IN ({placeholders})
        """
    )
    with get_engine().connect() as conn:
        rows = conn.execute(sql, params).mappings().all()

    now = _utcnow()
    copies: dict[str, str] = {}
    for row in rows:
        expires_at = _parse_datetime(row["expires_at"])
        if expires_at and expires_at > now:
            copies[row["product_id"]] = row["copy_text"]
    return copies


def save_marketing_copies_cache(
    template_key: str,
    copies: list[dict[str, str]],
    *,
    ttl_days: int = 14,
) -> None:
    ensure_cache_tables()
    now = _utcnow()
    expires_at = now + timedelta(days=ttl_days)
    with get_engine().begin() as conn:
        for item in copies:
            product_id = str(item.get("product_id", ""))
            copy_text = str(item.get("copy", ""))
            if not product_id or not copy_text:
                continue
            params = {
                "cache_key": f"copy:{template_key}:{product_id}",
                "product_id": product_id,
                "template_key": template_key,
                "copy_text": copy_text,
                "generated_at": now,
                "expires_at": expires_at,
                "updated_at": now,
            }
            result = conn.execute(
                text(
                    """
                    UPDATE marketing_copy_cache
                    SET copy_text = :copy_text,
                        generated_at = :generated_at,
                        expires_at = :expires_at,
                        updated_at = :updated_at
                    WHERE cache_key = :cache_key
                    """
                ),
                params,
            )
            if result.rowcount == 0:
                conn.execute(
                    text(
                        """
                        INSERT INTO marketing_copy_cache (
                          cache_key, product_id, template_key, copy_text,
                          generated_at, expires_at, updated_at
                        ) VALUES (
                          :cache_key, :product_id, :template_key, :copy_text,
                          :generated_at, :expires_at, :updated_at
                        )
                        """
                    ),
                    params,
                )


def fetch_inventory_by_product_ids(product_ids: list[str]) -> dict[str, dict[str, Any]]:
    """Fetch inventory rows keyed by product id."""
    product_ids = list(dict.fromkeys(pid for pid in product_ids if pid))
    if not product_ids:
        return {}

    params = {f"pid_{idx}": pid for idx, pid in enumerate(product_ids)}
    placeholders = ", ".join(f":{key}" for key in params)
    sql = text(
        f"""
        SELECT
          product_id,
          available_stock,
          reserved_stock,
          safety_stock,
          low_stock_threshold,
          purchase_limit,
          last_checked_at
        FROM inventory
        WHERE product_id IN ({placeholders})
        """
    )

    with get_engine().connect() as conn:
        rows = conn.execute(sql, params).mappings().all()

    return {
        row["product_id"]: {
            "available_stock": int(row["available_stock"] or 0),
            "reserved_stock": int(row["reserved_stock"] or 0),
            "safety_stock": int(row["safety_stock"] or 0),
            "low_stock_threshold": int(row["low_stock_threshold"] or 0),
            "purchase_limit": (
                int(row["purchase_limit"]) if row["purchase_limit"] is not None else None
            ),
            "last_checked_at": row["last_checked_at"],
        }
        for row in rows
    }


def fetch_account_by_username(username: str) -> dict[str, Any] | None:
    sql = text(
        """
        SELECT
          a.user_id,
          a.username,
          a.password_hash,
          a.display_name,
          a.avatar_url,
          a.is_active,
          u.city,
          u.segments,
          u.preferred_categories
        FROM user_accounts a
        JOIN users u ON u.user_id = a.user_id
        WHERE a.username = :username
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"username": username}).mappings().first()
    return _account_row_to_dict(row) if row else None


def fetch_account_by_user_id(user_id: str) -> dict[str, Any] | None:
    sql = text(
        """
        SELECT
          a.user_id,
          a.username,
          a.password_hash,
          a.display_name,
          a.avatar_url,
          a.is_active,
          u.city,
          u.segments,
          u.preferred_categories
        FROM user_accounts a
        JOIN users u ON u.user_id = a.user_id
        WHERE a.user_id = :user_id
        LIMIT 1
        """
    )
    with get_engine().connect() as conn:
        row = conn.execute(sql, {"user_id": user_id}).mappings().first()
    return _account_row_to_dict(row) if row else None


def touch_account_login(user_id: str) -> None:
    sql = text("UPDATE user_accounts SET last_login_at = CURRENT_TIMESTAMP WHERE user_id = :user_id")
    with get_engine().begin() as conn:
        conn.execute(sql, {"user_id": user_id})


def _row_to_product(row: Any) -> Product:
    return Product(
        product_id=row["product_id"],
        name=row["name"],
        category=row["category"],
        price=_to_float(row["price"]),
        description=row["description"] or "",
        brand=row["brand"] or "",
        seller_id=row["seller_id"] or "",
        stock=int(row["stock"] or 0),
        tags=_json_list(row["tags"]),
        score=_to_float(row["score"]),
        image_url=row["image_url"] or "",
    )


def _account_row_to_dict(row: Any) -> dict[str, Any]:
    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "password_hash": row["password_hash"],
        "display_name": row["display_name"],
        "avatar_url": row["avatar_url"] or "",
        "is_active": bool(row["is_active"]),
        "city": row["city"],
        "segments": _json_list(row["segments"]),
        "preferred_categories": _json_list(row["preferred_categories"]),
    }


def _row_to_user_profile(row: Any) -> UserProfile:
    segments = []
    for raw_segment in _json_list(row["segments"]):
        try:
            segments.append(UserSegment(raw_segment))
        except ValueError:
            continue

    return UserProfile(
        user_id=row["user_id"],
        age=int(row["age"]) if row["age"] is not None else None,
        gender=row["gender"],
        city=row["city"],
        segments=segments or [UserSegment.ACTIVE],
        preferred_categories=_json_list(row["preferred_categories"]),
        price_range=(
            _to_float(row["price_min"]),
            _to_float(row["price_max"]) or 10000.0,
        ),
        recent_views=_json_list(row["recent_views"]),
        recent_purchases=_json_list(row["recent_purchases"]),
        rfm_score=_json_dict(row["rfm_score"]),
        real_time_tags=_json_dict(row["real_time_tags"]),
    )


def _json_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return []
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
    return []


def _json_list_of_dicts(value: Any) -> list[dict[str, str]]:
    if value is None:
        return []
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return []
    if not isinstance(value, list):
        return []
    result = []
    for item in value:
        if isinstance(item, dict):
            result.append({str(k): str(v) for k, v in item.items()})
    return result


def _json_dict(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def _json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _utcnow() -> datetime:
    return datetime.utcnow()


def _parse_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            return None
    return None


def _to_float(value: Any) -> float:
    if isinstance(value, Decimal):
        return float(value)
    if value is None:
        return 0.0
    return float(value)
