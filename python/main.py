from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from typing import Any

import structlog
import uvicorn
from fastapi import Depends, FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.dirname(__file__))

from config import get_settings
from models.schemas import (
    AuthUser,
    LoginRequest,
    LoginResponse,
    RecommendationRequest,
    RecommendationResponse,
)
from orchestrator.graph import build_recommendation_graph
from services.ab_test import ABTestEngine
from services.auth import (
    account_to_auth_user,
    authenticate_user,
    create_access_token,
    get_current_user,
)
from services.metrics import MetricsCollector
from services.database import fetch_products, get_user_pool, save_user_pool, fetch_products_by_ids
logger = structlog.get_logger()
settings = get_settings()

ab_engine = ABTestEngine()
metrics_collector = MetricsCollector()
rec_graph: Any = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rec_graph
    rec_graph = build_recommendation_graph(ab_engine=ab_engine)
    logger.info("app.startup", model=settings.llm_model, orchestrator="langgraph")
    yield
    logger.info("app.shutdown")


app = FastAPI(
    title="Multi-Agent E-Commerce Recommendation System",
    description="LangGraph based multi-agent e-commerce recommendation system",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def index():
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model": settings.llm_model,
        "orchestrator": "langgraph",
    }


@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    account = authenticate_user(request.username, request.password)
    return LoginResponse(
        access_token=create_access_token(account["user_id"]),
        expires_in=settings.auth_token_ttl_seconds,
        user=account_to_auth_user(account),
    )


@app.get("/api/v1/auth/me", response_model=AuthUser)
async def me(user: AuthUser = Depends(get_current_user)):
    return user


import asyncio

async def refill_recommendation_pool(user: AuthUser, exclude_ids: list[str]):
    request = RecommendationRequest(
        user_id=user.user_id,
        scene="homepage",
        num_items=100,
        page=1,
        exclude_ids=exclude_ids,
        context={
            "preferred_categories": user.preferred_categories,
            "segments": user.segments,
        },
    )
    response = await _recommend_with_graph(request)
    new_pool_items = [
        {
            "product_id": p.product_id,
            "marketing_copy": next((m["copy"] for m in response.marketing_copies if m["product_id"] == p.product_id), "")
        }
        for p in response.products
    ]
    
    pool_data = await asyncio.to_thread(get_user_pool, user.user_id)
    pool = pool_data["pool"]
    seen = pool_data["seen"]
    
    pool.extend(new_pool_items)
    if len(pool) > 300:
        pool = pool[-300:]
        
    await asyncio.to_thread(save_user_pool, user.user_id, pool, seen, 0)

@app.get("/api/v1/me/recommendations", response_model=RecommendationResponse)
async def my_recommendations(
    background_tasks: BackgroundTasks,
    num_items: int = 15,
    page: int = 1,
    category: str | None = None,
    query: str | None = None,
    user: AuthUser = Depends(get_current_user),
):
    import time
    start_time = time.time()
    
    num_items = max(1, min(num_items, 15))
    
    # Decouple Category/Search from Agent
    if (category and category != "all") or query:
        offset = (max(1, page) - 1) * num_items
        products = await asyncio.to_thread(
            fetch_products, num_items, offset, user.preferred_categories, category, query
        )
        return RecommendationResponse(
            request_id=f"direct_{user.user_id}_{int(time.time())}",
            user_id=user.user_id,
            scene="category_search",
            products=products,
            marketing_copies=[],
            total_latency_ms=(time.time() - start_time) * 1000,
            agent_results={"recall_source": "mysql_direct"}
        )

    # Cache Pool Mechanism for "All Recommendations"
    pool_data = await asyncio.to_thread(get_user_pool, user.user_id)
    pool = pool_data["pool"]
    seen = pool_data["seen"]
    consumed_count = pool_data["consumed_count"]
    
    # If pool is exhausted or initially empty, refill synchronously
    if len(pool) < num_items:
        request = RecommendationRequest(
            user_id=user.user_id,
            scene="homepage",
            num_items=100,
            page=1,
            exclude_ids=seen,
            context={"preferred_categories": user.preferred_categories, "segments": user.segments},
        )
        response = await _recommend_with_graph(request)
        new_pool_items = [
            {"product_id": p.product_id, "marketing_copy": next((m["copy"] for m in response.marketing_copies if m["product_id"] == p.product_id), "")}
            for p in response.products
        ]
        pool.extend(new_pool_items)
        if len(pool) > 300:
            pool = pool[-300:]
        consumed_count = 0
        
    # Pop items from the pool
    popped_items = pool[:num_items]
    pool = pool[num_items:]
    
    popped_ids = [item["product_id"] for item in popped_items]
    seen.extend(popped_ids)
    consumed_count += len(popped_items)
    
    # Async Trigger for Refill
    if consumed_count >= 60:
        background_tasks.add_task(refill_recommendation_pool, user, seen.copy())
        consumed_count = 0
        
    await asyncio.to_thread(save_user_pool, user.user_id, pool, seen, consumed_count)
    
    # Hydrate products
    products = await asyncio.to_thread(fetch_products_by_ids, popped_ids)
    marketing_copies = [{"product_id": item["product_id"], "copy": item["marketing_copy"]} for item in popped_items]
    
    response = RecommendationResponse(
        request_id=f"pool_{user.user_id}_{int(time.time())}",
        user_id=user.user_id,
        scene="homepage_pool",
        products=products,
        marketing_copies=marketing_copies,
        total_latency_ms=(time.time() - start_time) * 1000,
        agent_results={"recall_source": "pool_cache", "consumed_count": consumed_count}
    )
    _collect_metrics(response)
    return response


@app.post("/api/v1/recommend", response_model=RecommendationResponse)
async def recommend(request: RecommendationRequest):
    response = await _recommend_with_graph(request)
    _collect_metrics(response)
    return response


@app.post("/api/v1/recommend/graph", response_model=RecommendationResponse)
async def recommend_via_graph(request: RecommendationRequest):
    response = await _recommend_with_graph(request)
    _collect_metrics(response)
    return response


async def _recommend_with_graph(request: RecommendationRequest) -> RecommendationResponse:
    global rec_graph
    if rec_graph is None:
        rec_graph = build_recommendation_graph(ab_engine=ab_engine)

    result = await rec_graph.ainvoke(
        {
            "user_id": request.user_id,
            "scene": request.scene,
            "num_items": request.num_items,
            "page": request.page,
            "category": request.category,
            "query": request.query,
            "context": request.context,
        }
    )
    return RecommendationResponse(
        request_id=result.get("request_id"),
        user_id=result.get("user_id"),
        products=result.get("final_products", []),
        marketing_copies=result.get("marketing_copies", []),
        experiment_group=result.get("experiment_group", "control"),
        agent_results=result.get("agent_results", {}),
        total_latency_ms=float(result.get("total_latency_ms", 0.0)),
    )


@app.get("/api/v1/experiments")
async def get_experiments():
    experiments = {}
    for exp_id, exp in ab_engine.experiments.items():
        experiments[exp_id] = {
            "name": exp.name,
            "enabled": exp.enabled,
            "groups": [
                {
                    "name": g.name,
                    "weight": g.weight,
                    "config": g.config,
                    "successes": g.successes,
                    "failures": g.failures,
                }
                for g in exp.groups
            ],
            "stats": ab_engine.get_stats(exp_id),
        }
    return experiments


@app.get("/api/v1/metrics")
async def get_metrics():
    return {
        "agents": metrics_collector.get_agent_stats(),
        "business": metrics_collector.get_business_stats(),
    }


@app.post("/api/v1/experiments/{experiment_id}/outcome")
async def record_outcome(experiment_id: str, group: str, success: bool):
    ab_engine.record_outcome(experiment_id, group, success)
    return {"status": "recorded"}


def _collect_metrics(response: RecommendationResponse):
    for name, result in response.agent_results.items():
        metrics_collector.record_agent_call(
            agent_name=name,
            success=bool(getattr(result, "success", False)),
            latency_ms=float(getattr(result, "latency_ms", 0.0)),
            error=str(getattr(result, "error", "") or ""),
        )


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
