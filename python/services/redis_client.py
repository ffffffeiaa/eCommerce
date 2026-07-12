import os
import json
from typing import Any
import redis.asyncio as redis
from config import get_settings

settings = get_settings()

redis_url = settings.redis_url
redis_client = redis.from_url(redis_url, encoding="utf-8", decode_responses=True)

async def get_redis():
    """Dependency injection for Redis"""
    return redis_client

async def get_user_pool(user_id: str) -> dict[str, Any]:
    """Retrieve user pool data from Redis"""
    pool_key = f"user_pool:{user_id}:pool"
    seen_key = f"user_pool:{user_id}:seen"
    count_key = f"user_pool:{user_id}:consumed_count"

    # Execute pipelined commands for efficiency
    async with redis_client.pipeline() as pipe:
        pipe.lrange(pool_key, 0, -1)
        pipe.smembers(seen_key)
        pipe.get(count_key)
        results = await pipe.execute()

    pool_data = results[0]
    seen_data = results[1]
    consumed_count = results[2]

    return {
        "pool": [json.loads(item) for item in pool_data] if pool_data else [],
        "seen": list(seen_data) if seen_data else [],
        "consumed_count": int(consumed_count) if consumed_count else 0
    }

async def save_user_pool(user_id: str, pool: list[dict[str, str]], seen: list[str], consumed_count: int) -> None:
    """Save user pool data to Redis"""
    pool_key = f"user_pool:{user_id}:pool"
    seen_key = f"user_pool:{user_id}:seen"
    count_key = f"user_pool:{user_id}:consumed_count"

    async with redis_client.pipeline() as pipe:
        # Clear existing pool list and save new one
        pipe.delete(pool_key)
        if pool:
            pool_items = [json.dumps(item) for item in pool]
            pipe.rpush(pool_key, *pool_items)
            
        # Update seen set (add new seen items)
        if seen:
            pipe.sadd(seen_key, *seen)
            
        # Update consumed count
        pipe.set(count_key, consumed_count)
        
        # Optional: Set expiry to clean up inactive users (e.g., 7 days)
        pipe.expire(pool_key, 604800)
        pipe.expire(seen_key, 604800)
        pipe.expire(count_key, 604800)
        
        await pipe.execute()
