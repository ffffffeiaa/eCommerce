# 多 Agent 电商推荐系统简历与面试文档

本文档基于当前仓库重新梳理，重点服务于实习投递和面试表达。当前代码主线是：

- 前端：Vue 3 + Vite，实现登录、推荐商品流、分类筛选、搜索、加载更多、营销文案展示。
- 后端：FastAPI + LangGraph，实现推荐链路 API、登录鉴权、A/B 实验、指标接口。
- Agent：用户画像 Agent、商品推荐 Agent、库存决策 Agent、营销文案 Agent。
- 数据：MySQL 存用户、商品、库存、缓存、实验等业务数据；Redis 存用户推荐池和已看集合，也保留了实时行为特征 Feature Store 的设计。
- 大模型：通过 LangChain 的 `ChatOpenAI` 兼容接口调用 MiniMax/OpenAI 风格模型，做画像分析、商品重排、营销文案生成。

重要口径：当前仓库实际实现的是推荐模块。售前和售后模块还没有代码落地，下面会给出完整的多 Agent + LangGraph 扩展设计。简历建议写成“完成推荐主链路，并设计售前/售后扩展方案”，这样既有亮点，也不容易被追问代码时卡住。

## 1. 简历项目介绍

### 1.1 项目名称

推荐写法：

```text
基于 LangGraph 的多 Agent 智能电商推荐系统
```

如果你想突出前后端完整性：

```text
多 Agent 智能电商推荐与导购系统
```

如果岗位偏 AI Agent：

```text
基于 LangGraph Supervisor 编排的电商推荐 Agent 系统
```

### 1.2 一句话介绍

```text
该项目是一个面向电商首页推荐场景的 AI Agent 应用，使用 Vue 3 + FastAPI 构建前后端，基于 LangGraph 编排用户画像、商品推荐、库存校验和营销文案生成多个 Agent，实现个性化商品推荐、缓存加速、A/B 实验和可演示的商品流页面。
```

### 1.3 简历项目经历稳妥版

```text
基于 LangGraph 的多 Agent 智能电商推荐系统 | 个人项目 | 2026.07

• 基于 Vue 3 + FastAPI 构建前后端分离的电商推荐应用，实现登录鉴权、首页推荐、分类筛选、商品搜索、分页加载和营销文案展示。
• 设计并实现 LangGraph 状态图推荐链路，编排用户画像、商品推荐、库存决策、营销文案 4 个 Agent，完成“画像分析 - 商品召回/重排 - 库存过滤 - 文案生成 - 结果聚合”的推荐流程。
• 使用 MySQL 存储用户画像、商品、库存、推荐缓存和文案缓存，基于 SQLAlchemy 封装商品召回、库存批量查询、画像缓存和首页推荐缓存等数据访问逻辑。
• 基于 Redis 实现用户推荐池机制，维护待展示商品、已曝光商品和消费计数，支持首页推荐缓存复用、去重展示和后台补池，降低重复 LLM 调用成本。
• 集成 LangChain + MiniMax/OpenAI 兼容接口完成用户画像结构化输出、LLM 商品重排和个性化营销文案生成，并通过 JSON 输出约束和敏感词过滤提升稳定性与合规性。
• 实现 A/B 实验引擎，使用用户 ID 哈希分桶保证实验组一致性，并支持 Thompson Sampling 动态调流和实验指标聚合。

技术栈：Vue 3、Vite、FastAPI、LangGraph、LangChain、Pydantic、MySQL、Redis、SQLAlchemy、Docker、Nginx
```

### 1.4 简历项目经历增强版

这个版本可以在你想突出“完整电商智能体系统”时使用，但要注意面试时把售前/售后说成扩展设计或规划能力，不要说仓库里已经完整实现。

```text
多 Agent 智能电商推荐与导购系统 | 个人项目 | 2026.07

• 基于 Vue 3 + FastAPI + LangGraph 构建电商智能推荐系统，完成用户登录、个性化推荐、分类搜索、商品卡片展示和营销文案展示等完整业务闭环。
• 采用 Supervisor/StateGraph 编排思想，将推荐链路拆分为用户画像、商品推荐、库存决策、营销文案 4 个专业 Agent，减少单 Agent 上下文污染，并提升模块可维护性。
• 基于 MySQL 设计用户、商品、库存、推荐缓存、文案缓存、实验指标等表结构，结合 SQLAlchemy 实现商品召回、库存批量校验、画像缓存、首页推荐缓存和文案缓存。
• 基于 Redis 设计用户推荐池，使用 List 存待展示商品、Set 存已曝光商品、计数器触发后台补池，支持分页加载时的去重推荐和低延迟返回。
• 通过 Prompt Engineering 约束 LLM 输出 JSON，完成用户画像分析、商品重排和个性化文案生成，并结合模板路由和广告敏感词过滤提升生成质量。
• 设计售前导购和售后客服的多 Agent 扩展方案：售前使用商品知识库 RAG、对比 Agent、优惠 Agent；售后使用订单查询、退换货政策 RAG、工单流转和人工接管节点。

技术栈：Vue 3、FastAPI、LangGraph、LangChain、RAG、Prompt Engineering、MySQL、Redis、Docker、Nginx
```

### 1.5 30 秒项目介绍

```text
我做了一个多 Agent 电商推荐系统，前端用 Vue 3，后端用 FastAPI，核心推荐流程用 LangGraph 编排。系统会先根据登录用户读取画像和偏好，再从 MySQL 商品库召回商品，结合规则或 LLM 重排，经过库存 Agent 过滤后生成个性化营销文案。为了降低延迟和 LLM 成本，我还做了用户推荐池、画像缓存、首页推荐缓存和文案缓存，并实现了 A/B 实验分桶。
```

### 1.6 1 分钟项目介绍

```text
这个项目的目标是把传统电商首页推荐改造成可扩展的 AI Agent 系统。前端是 Vue 3 单页应用，支持登录、搜索、分类和加载更多；后端是 FastAPI，提供鉴权、推荐、实验和指标接口。

核心技术上，我用 LangGraph 搭了一条推荐状态图，主要节点包括初始化实验和缓存、并行执行用户画像与商品召回、商品重排、库存校验、营销文案生成、缓存保存和结果聚合。每个专业 Agent 继承统一的 BaseAgent，支持重试、耗时统计和降级返回。

数据层用 MySQL 存业务主数据和缓存，用 Redis 做用户推荐池。推荐池会保存待展示商品和已曝光商品，用户翻页时直接从池里取，消耗到一定数量后后台补池，这样既能减少重复推荐，也能降低 LLM 调用频率。项目还实现了用户 ID 哈希分桶的 A/B 实验和 Thompson Sampling 动态调流，方便对比规则重排和 LLM 重排效果。
```

### 1.7 STAR 版项目话术

```text
S 背景：
传统电商推荐通常存在三个问题：推荐结果缺少个性化解释，推荐商品可能和库存脱节，搜索/筛选和首页推荐链路割裂，而且每次请求都实时计算会导致延迟和模型调用成本较高。

T 任务：
我希望做一个能演示、能扩展、能面试讲清楚的电商智能推荐系统，用多 Agent 架构拆分复杂任务，并用缓存和实验机制增强工程完整性。

A 行动：
我使用 Vue 3 + FastAPI 构建前后端，使用 LangGraph 构建推荐状态图。后端拆分了用户画像 Agent、商品推荐 Agent、库存 Agent 和营销文案 Agent。商品数据、用户画像、库存和缓存落在 MySQL 中，推荐池落在 Redis 中。推荐请求先走缓存和推荐池，未命中时再进入 LangGraph 计算链路。LLM 侧通过 Prompt 约束 JSON 输出，用于画像生成、商品重排和营销文案生成；文案生成后做敏感词替换。实验侧用哈希分桶和 Thompson Sampling 支持推荐策略对比。

R 结果：
最终项目形成了完整可演示的电商推荐应用，不只是一个后端接口。系统具备推荐生成、库存过滤、文案生成、缓存复用、用户鉴权、A/B 实验和 Docker 部署能力，也为售前导购、售后客服等多 Agent 模块预留了同构扩展路径。
```

## 2. 当前项目具体介绍

### 2.1 项目整体定位

这个项目不是传统意义上的“训练一个推荐模型”，而是一个“推荐业务编排系统”。它更像一个 AI 应用后端，把用户画像、商品库、库存表、缓存、大模型和前端展示串起来。

你可以这样理解：

- 传统推荐模型关注“给用户排哪些商品”。
- 本项目关注“如何用多个 Agent 完成一个可上线形态的推荐工作流”。
- 推荐系统能力来自规则召回、用户画像、LLM 重排、库存过滤、文案生成和缓存策略的组合。

### 2.2 用户使用流程

```text
1. 用户打开 Vue 前端。
2. 用户输入账号密码登录。
3. 前端保存后端返回的 Bearer Token。
4. 前端调用 /api/v1/me/recommendations 获取推荐商品。
5. 如果用户选择“全部推荐”，后端优先从 Redis 用户推荐池取商品。
6. 如果推荐池不足，后端进入 LangGraph 推荐链路，生成一批新商品并补池。
7. 如果用户选择分类或搜索，后端直接查 MySQL 商品库，避免让 Agent 处理简单筛选任务。
8. 前端用 ProductCard 展示商品、价格、库存和营销文案。
9. 用户点击“加载更多”，前端递增 page，再次请求后端。
```

### 2.3 后端 API

核心入口在 `python/main.py`。

| 接口 | 方法 | 作用 |
| --- | --- | --- |
| `/health` | GET | 健康检查，返回模型和编排器信息 |
| `/api/v1/auth/login` | POST | 登录，校验账号密码，返回 token 和用户信息 |
| `/api/v1/auth/me` | GET | 根据 Bearer Token 获取当前用户 |
| `/api/v1/me/recommendations` | GET | 当前前端主要使用的推荐接口，支持分类、搜索、分页 |
| `/api/v1/recommend` | POST | 通用推荐接口，直接走 LangGraph |
| `/api/v1/recommend/graph` | POST | LangGraph 推荐接口 |
| `/api/v1/experiments` | GET | 查看实验配置和统计 |
| `/api/v1/metrics` | GET | 查看内存中的 Agent 指标 |
| `/api/v1/experiments/{experiment_id}/outcome` | POST | 记录实验结果，更新 Thompson Sampling 后验 |

### 2.4 前端结构

前端在 `frontend/src`。

```text
frontend/src/App.vue
  管理登录态。没有 token 时展示 Login，有 token 时展示 Home。

frontend/src/components/Login.vue
  登录表单，调用 /api/v1/auth/login，保存 access_token。

frontend/src/components/Home.vue
  推荐首页，维护搜索词、分类、页码、商品列表和营销文案 Map。

frontend/src/components/ProductCard.vue
  商品卡片，展示品牌、类目、标题、价格、库存和文案。

frontend/src/utils/api.js
  统一封装 fetch，自动携带 Bearer Token，处理错误响应。
```

前端面试重点：

- 使用 Vue 3 Composition API：`ref`、`reactive`、`onMounted`、`defineProps`、`defineEmits`。
- 登录态保存在 `localStorage`，刷新页面后通过 `/api/v1/auth/me` 自动恢复。
- API 请求统一封装，避免每个组件重复写 token 和错误处理。
- 分类和搜索状态在 Home 组件内维护，触发 `fetchProducts(true)` 重置列表。
- 营销文案用 `Map` 按 `product_id` 存储，渲染卡片时快速查找。

### 2.5 LangGraph 推荐链路

核心文件：`python/orchestrator/graph.py`。

当前 `main.py` 实际启动的是 `build_recommendation_graph()`，不是旧版 `SupervisorOrchestrator`。`supervisor.py` 可以作为同思路的历史实现或备用实现来讲，但面试主讲建议放在 `graph.py`。

#### 状态图流程

```mermaid
flowchart TD
    A["init: 初始化 request_id、实验分组、缓存 key"] --> B{"是否命中首页缓存"}
    B -->|命中| C["serve_cache: 读取缓存商品和文案，再做库存校验"]
    B -->|未命中| D["parallel_phase1: 用户画像与商品召回并行"]
    D --> E["rerank: 根据实验配置选择规则重排或 LLM 重排"]
    E --> F["inventory: 批量查库存，过滤缺货商品"]
    F --> G["marketing_copy: 读取或生成个性化文案"]
    G --> H["save_cache: 保存首页推荐缓存"]
    C --> I["aggregate: 统计总耗时并返回"]
    H --> I
```

#### 节点解释

1. `init_node`
   - 生成 `request_id`。
   - 记录开始时间。
   - 调用 A/B 实验引擎给用户分组。
   - 计算首页缓存 key。
   - 如果画像缓存存在，尝试读取首页推荐缓存。

2. `serve_cache_node`
   - 从缓存中取商品 ID。
   - 再查一次商品表补齐商品详情。
   - 再走库存 Agent 校验，防止缓存商品已经缺货。
   - 读取缓存里的营销文案。

3. `parallel_phase1`
   - 并行执行 `user_profile_node` 和 `product_recall_node`。
   - 用户画像节点优先读画像缓存，未命中再调用 LLM 画像 Agent，失败时从 users 表兜底。
   - 商品召回节点先不依赖画像，从 MySQL 按分数、库存、更新时间等召回候选商品。

4. `rerank_node`
   - 根据 A/B 实验配置决定是否启用 LLM 重排。
   - control 组走规则重排。
   - treatment_llm 组走 LLM 重排。

5. `inventory_node`
   - 批量读取 `inventory` 表。
   - 过滤库存为 0 的商品。
   - 生成低库存预警和限购策略。

6. `marketing_copy_node`
   - 根据用户分群选择 Prompt 模板。
   - 先查文案缓存，缺失的商品再调用 LLM 生成。
   - 生成后写入文案缓存。

7. `save_cache_node`
   - 将首页推荐商品 ID 和文案保存到 MySQL 推荐缓存表。
   - 缓存 TTL 当前为 30 分钟。

8. `aggregate_node`
   - 计算端到端耗时。
   - 组装最终响应。

### 2.6 四个 Agent 职责

#### 用户画像 Agent

文件：`python/agents/user_profile_agent.py`

输入：

- `user_id`
- `context`
- 可能包含用户偏好类目、分群、最近浏览、最近购买、订单金额等信息

处理：

- 调用 `_collect_behavior` 收集行为数据。
- 如果注入了 `FeatureStore`，可以从 Redis 获取实时行为特征。
- 否则使用请求 context 和用户表中的已知偏好。
- 调用 LLM，让模型输出固定 JSON。
- `_parse_profile` 容错解析 JSON，处理模型输出 Markdown 代码块的情况。

输出：

- `UserProfile`
- 包括 `segments`、`preferred_categories`、`price_range`、`rfm_score`、`real_time_tags`

面试亮点：

- Prompt 约束结构化输出。
- Pydantic 做数据模型校验。
- 画像失败时可以从 users 表兜底。
- 不依赖写死的电子产品偏好，而是尊重数据库用户偏好。

#### 商品推荐 Agent

文件：`python/agents/product_rec_agent.py`

输入：

- `user_profile`
- `num_items`
- `page`
- `category`
- `query`
- `exclude_ids`
- `use_llm`

处理：

- `_recall` 调用 `fetch_products` 从 MySQL 召回商品。
- 分类和搜索由 SQL 过滤。
- 如果有用户画像且 `use_llm=True`，调用 LLM 重排。
- 如果不使用 LLM，则用规则打分重排：商品分数、偏好类目、价格区间、库存加权。
- `_scatter_products` 按类目打散，避免连续推荐同一类目。

输出：

- 商品列表 `Product[]`
- 召回策略字符串，例如 `mysql_products+llm_rerank_scattered`

面试亮点：

- 当前不是 Milvus 向量检索，而是 MySQL 召回 + 规则/LLM 重排。
- 召回和重排分层，便于后续加入 RAG 或向量检索。
- 分类搜索直接查库，首页推荐走 Agent，是工程上很务实的拆分。

#### 库存决策 Agent

文件：`python/agents/inventory_agent.py`

输入：

- 推荐候选商品列表

处理：

- 批量查询 `inventory` 表。
- 库存为 0 的商品直接过滤。
- 低于安全库存输出 `critical` 预警。
- 低于低库存阈值输出 `warning` 预警。
- 根据库存和商品标签计算限购数量。

输出：

- `available_products`
- `low_stock_alerts`
- `purchase_limits`

面试亮点：

- 推荐系统不能只关心相关性，还要关心可售性。
- 库存 Agent 代表业务规则与推荐结果的协同。
- 缓存命中时仍然重新校验库存，避免缓存里的商品已经不可售。

#### 营销文案 Agent

文件：`python/agents/marketing_copy_agent.py`

输入：

- 用户画像
- 最终商品列表

处理：

- 根据用户分群选择 Prompt 模板。
- 新客、高价值、价格敏感、活跃、流失风险用户分别使用不同文案风格。
- LLM 输出 JSON 数组。
- `_parse_copies` 解析 JSON。
- `_compliance_check` 替换广告法敏感词。

输出：

- `[{product_id, copy}]`
- `prompt_template_used`

面试亮点：

- Prompt Engineering 不是只写一句提示词，而是模板路由、结构化输出、结果解析和合规后处理。
- 文案缓存 TTL 当前为 14 天，能显著降低重复 LLM 调用。

### 2.7 数据库设计

核心 SQL 文件：`python/db/schema.sql`。

主要表：

| 表 | 作用 |
| --- | --- |
| `users` | 用户画像字段，包括分群、偏好类目、价格区间、RFM、实时标签 |
| `user_accounts` | 登录账号、密码哈希、展示名、是否启用 |
| `products` | 商品主数据，包含类目、价格、品牌、库存、标签、评分、图片 |
| `inventory` | 库存详情，包含可用库存、安全库存、低库存阈值、限购 |
| `user_behaviors` | 用户行为事件，支持 view/click/purchase/favorite/cart |
| `recommendation_requests` | 推荐请求日志 |
| `recommendation_items` | 推荐商品明细 |
| `marketing_copies` | 文案明细 |
| `user_profile_cache` | 用户画像缓存 |
| `homepage_recommendation_cache` | 首页推荐缓存 |
| `marketing_copy_cache` | 文案缓存 |
| `agent_call_logs` | Agent 调用日志设计 |
| `experiments`、`experiment_groups`、`experiment_metrics` | 实验配置和指标设计 |

数据访问文件：`python/services/database.py`。

这里用的是 SQLAlchemy Core 风格的 `text()` SQL，而不是 ORM 映射类。好处是 SQL 可控、便于复杂查询和面试解释；缺点是类型约束和对象关系管理不如 ORM 自动。

### 2.8 Redis 推荐池

文件：`python/services/redis_client.py` 和 `python/main.py`。

Redis 使用了三个 key：

```text
user_pool:{user_id}:pool
  List，保存待展示商品和对应文案。

user_pool:{user_id}:seen
  Set，保存用户已经看过的 product_id。

user_pool:{user_id}:consumed_count
  String/计数器，记录消费数量。
```

推荐池流程：

```text
1. 前端请求 /api/v1/me/recommendations。
2. 如果是全部推荐，后端读取 Redis pool。
3. 如果 pool 数量不足，同步调用 LangGraph 生成 100 个推荐商品补池。
4. 每次请求从 pool 头部取 num_items 个商品。
5. 取出的商品 ID 加入 seen，避免后续重复召回。
6. consumed_count 达到 60 后，使用 FastAPI BackgroundTasks 后台补池。
7. pool、seen、count 都设置 7 天 TTL。
```

这个设计的价值：

- 前端分页加载时不用每一页都调用 LLM。
- 已曝光商品通过 `seen` 排除，减少重复推荐。
- 后台补池让用户滑动加载更平滑。
- Redis pipeline 减少网络往返。

### 2.9 A/B 实验

文件：`python/services/ab_test.py`。

默认实验：

- `rec_strategy`
  - control：`rule_based`
  - treatment_llm：`llm`
- `copy_style`
  - formal
  - casual

核心机制：

```text
bucket = md5(user_id + experiment_id) % 100
```

这样同一个用户在同一个实验中每次都会进入同一组，保证体验一致，也避免实验数据污染。

Thompson Sampling：

- 每个实验组维护 `successes` 和 `failures`。
- 使用 Beta 分布采样。
- 采样值最高的组获得本次流量。
- 效果好的组会逐渐拿到更多流量，但仍保留探索空间。

当前主链路在 `graph.py` 中使用的是 `assign()`，也就是固定分桶；`assign_thompson()` 和 `record_outcome()` 已实现，可用于动态调流。

### 2.10 登录鉴权

文件：`python/services/auth.py`。

实现方式：

- 密码使用 PBKDF2-SHA256 校验。
- Token 是自定义 HMAC 签名 token，结构是 `payload.signature`。
- payload 中包含：
  - `sub`：用户 ID
  - `exp`：过期时间
  - `iat`：签发时间
- FastAPI 使用 `HTTPBearer` 从请求头读取 `Authorization: Bearer xxx`。

面试注意：

- 这是轻量自实现 token，不是标准 JWT。
- 优点是实现简单，依赖少。
- 生产环境更推荐使用标准 JWT 库、密钥轮换、刷新 token、HTTPS 和更严格的权限控制。

## 3. 售前和售后模块扩展设计

当前仓库代码只有推荐主链路。下面内容是“如果把项目扩成完整电商智能体系统，售前和售后应该怎么做”。面试建议口径：

```text
当前代码中我优先落地了推荐模块，售前和售后模块采用同样的 LangGraph + 多 Agent 架构设计。它们和推荐模块共享用户画像、商品库、库存、订单和政策知识库，后续可以作为独立 graph 接入 FastAPI。
```

### 3.1 总体扩展架构

```mermaid
flowchart LR
    FE["Vue 前端"] --> API["FastAPI Gateway"]
    API --> Router["意图路由"]
    Router --> RecGraph["推荐 Graph"]
    Router --> PresaleGraph["售前导购 Graph"]
    Router --> AftersaleGraph["售后服务 Graph"]

    RecGraph --> DB["MySQL 商品/库存/用户"]
    PresaleGraph --> KB["RAG 知识库"]
    AftersaleGraph --> KB
    AftersaleGraph --> OrderDB["订单/物流/工单"]
    RecGraph --> Redis["Redis 缓存/推荐池"]
```

可以新增三个后端入口：

```text
POST /api/v1/chat/presale
POST /api/v1/chat/aftersale
POST /api/v1/chat/router
```

也可以前端做一个统一聊天框，后端通过意图识别把请求分配给推荐、售前或售后 Graph。

### 3.2 售前模块设计

售前目标：

- 回答用户购买前的问题。
- 做商品对比和参数解释。
- 根据预算和偏好推荐商品。
- 解释优惠、活动、配送、保修政策。
- 引导用户下单或加入购物车。

#### 售前 Agent 划分

| Agent | 职责 | 输入 | 输出 |
| --- | --- | --- | --- |
| 意图识别 Agent | 判断用户是在问参数、对比、价格、优惠、库存还是推荐 | 用户问题、会话历史 | intent、slots |
| 商品知识 RAG Agent | 从商品详情、FAQ、评价摘要中检索相关知识 | query、商品 ID、类目 | evidence、候选答案 |
| 商品对比 Agent | 对比多个商品的参数、价格、优缺点 | 商品列表、用户偏好 | 对比表、推荐理由 |
| 预算匹配 Agent | 根据预算、类目、偏好筛选商品 | 预算、偏好、商品库 | 推荐候选 |
| 优惠活动 Agent | 查询优惠券、满减、促销活动 | 商品 ID、用户等级 | 可用优惠、到手价 |
| 库存配送 Agent | 查询库存、发货地、预计送达时间 | 商品 ID、地址 | 可售状态、配送说明 |
| 回复生成 Agent | 汇总证据，生成自然语言答复 | 上述 Agent 结果 | 最终回答 |
| 安全合规 Agent | 检查夸大宣传、错误承诺、敏感话术 | 最终回答 | 修正后回答 |

#### 售前 LangGraph 流程

```mermaid
flowchart TD
    A["start: 接收用户问题"] --> B["intent: 意图识别和槽位抽取"]
    B --> C{"意图类型"}
    C -->|商品咨询| D["product_rag: 检索商品知识"]
    C -->|商品对比| E["compare: 多商品对比"]
    C -->|预算推荐| F["budget_match: 预算和偏好筛选"]
    C -->|优惠库存| G["promo_inventory: 优惠和库存查询"]
    D --> H["answer: 汇总生成"]
    E --> H
    F --> H
    G --> H
    H --> I["compliance: 合规检查"]
    I --> J["end: 返回答复和推荐商品"]
```

#### 售前 RAG 知识库

推荐知识库来源：

- 商品详情：`products.description`、`brand`、`tags`、`category`
- 商品参数：如果后续新增 `product_specs` 表，存屏幕、CPU、容量、材质、尺码等结构化参数
- 商品 FAQ：常见问题，例如“支持保修吗”“是否适合学生”
- 评价摘要：可以离线总结用户评价，存成文档
- 平台政策：配送、退换货、保修、发票、优惠券规则

RAG 处理流程：

```text
1. 文档清洗：把商品详情、FAQ、政策拆成 chunk。
2. Embedding：使用 embedding 模型把 chunk 转为向量。
3. 入库：存入 Milvus、FAISS、Chroma 或其他向量库。
4. 检索：根据用户问题召回 TopK 文档。
5. 重排：用关键词、BM25 或 LLM rerank 提升相关性。
6. 生成：把检索证据放入 Prompt，让 LLM 只基于证据回答。
7. 引用：返回 evidence 片段或商品 ID，方便前端展示依据。
```

售前模块面试话术：

```text
售前导购和推荐不完全一样。推荐是系统主动给商品，售前是用户带着问题来问。我的设计是先做意图识别，再按意图调用不同 Agent。如果用户问具体商品参数，就走商品知识 RAG；如果问两款商品怎么选，就走对比 Agent；如果问预算内推荐，就复用推荐 Agent 和预算匹配规则；最后统一由回复生成 Agent 汇总，并经过合规 Agent 防止夸大宣传。
```

### 3.3 售后模块设计

售后目标：

- 查询订单、物流、退款、退货、换货。
- 根据平台政策判断是否符合售后条件。
- 自动生成处理方案。
- 必要时创建工单并转人工。
- 对用户情绪进行识别，优先处理高风险投诉。

#### 售后 Agent 划分

| Agent | 职责 | 输入 | 输出 |
| --- | --- | --- | --- |
| 售后意图 Agent | 判断用户是查物流、退款、退货、换货、投诉还是发票问题 | 用户问题、会话历史 | intent、order_id、商品 ID |
| 订单查询 Agent | 查询订单状态、支付时间、商品、金额 | user_id、order_id | order_info |
| 物流 Agent | 查询物流节点和预计送达 | order_id、tracking_no | logistics_status |
| 政策 RAG Agent | 检索退换货、保修、发票、赔付政策 | intent、商品类目、订单状态 | policy_evidence |
| 退款退货决策 Agent | 判断是否符合退款/退货/换货条件 | order_info、policy | decision |
| 工单 Agent | 创建售后工单、记录处理动作 | decision、用户诉求 | ticket_id、status |
| 情绪识别 Agent | 判断用户是否愤怒、焦虑、投诉升级 | 用户消息 | sentiment、risk_level |
| 人工接管 Agent | 高风险或复杂情况转人工 | risk、decision | handoff_result |
| 回复生成 Agent | 生成清晰、安抚式回复 | 所有 Agent 结果 | final_answer |

#### 售后 LangGraph 流程

```mermaid
flowchart TD
    A["start: 接收售后问题"] --> B["intent: 意图识别"]
    B --> C["order_lookup: 查询订单"]
    C --> D{"是否需要物流"}
    D -->|是| E["logistics: 查询物流"]
    D -->|否| F["policy_rag: 检索售后政策"]
    E --> F
    F --> G["decision: 判断退款/退货/换货方案"]
    G --> H["sentiment: 情绪和风险识别"]
    H --> I{"是否高风险或需人工"}
    I -->|是| J["handoff: 创建工单并转人工"]
    I -->|否| K["ticket: 自动创建/更新售后工单"]
    J --> L["answer: 生成回复"]
    K --> L
    L --> M["end"]
```

#### 售后数据表扩展

可以新增：

```text
orders
  order_id, user_id, total_amount, status, paid_at, shipped_at, completed_at

order_items
  order_id, product_id, quantity, price

shipments
  order_id, tracking_no, carrier, status, latest_node, updated_at

after_sale_tickets
  ticket_id, user_id, order_id, type, status, decision, risk_level, created_at, updated_at

after_sale_messages
  ticket_id, role, content, created_at

policy_documents
  doc_id, type, title, content, version, effective_at
```

售后模块面试话术：

```text
售后模块的关键不是让 LLM 自己判断退款，而是让 LLM 做意图识别和语言生成，真正的决策要结合订单状态和政策 RAG 证据。比如用户要求退货，系统会先查订单是否签收、是否超过无理由退货期、商品类目是否支持退货，再由决策 Agent 输出结构化结论。高风险投诉会进入人工接管节点，这也是 LangGraph 适合的地方，因为它可以在图里插入 human-in-the-loop。
```

### 3.4 如何把售前/售后接入现有项目

后端新增文件建议：

```text
python/agents/presale_intent_agent.py
python/agents/product_qa_agent.py
python/agents/product_compare_agent.py
python/agents/promotion_agent.py
python/orchestrator/presale_graph.py

python/agents/aftersale_intent_agent.py
python/agents/order_lookup_agent.py
python/agents/policy_rag_agent.py
python/agents/refund_decision_agent.py
python/agents/ticket_agent.py
python/orchestrator/aftersale_graph.py

python/services/vector_store.py
python/services/order_service.py
python/services/ticket_service.py
```

前端新增：

```text
frontend/src/components/ChatPanel.vue
frontend/src/components/OrderService.vue
frontend/src/components/ProductAsk.vue
```

接口新增：

```text
POST /api/v1/presale/chat
POST /api/v1/aftersale/chat
GET  /api/v1/orders
GET  /api/v1/tickets
```

## 4. 涉及知识点详细梳理

### 4.1 Vue 3 + Vite

Vue 是前端渐进式框架，适合构建交互式页面。Vite 是现代前端构建工具，开发时启动快，生产时用 Rollup 打包。

本项目用法：

- `App.vue` 控制登录态。
- `Login.vue` 提交用户名密码，登录成功后把 token 存到 `localStorage`。
- `Home.vue` 拉取推荐数据，维护商品列表、分类、搜索、分页。
- `ProductCard.vue` 负责商品卡片展示。
- `api.js` 统一封装接口请求。

面试可讲点：

- Composition API 比 Options API 更适合复杂状态逻辑复用。
- `ref` 用于基本响应式数据，`reactive` 用于对象。
- `defineProps` 接收父组件数据，`defineEmits` 子组件通知父组件。
- Vite 通过 proxy 把 `/api` 转发到 FastAPI，解决开发环境跨域和路径问题。
- 生产环境用 Nginx 托管打包后的静态文件，并把 `/api/` 反向代理到后端容器。

### 4.2 FastAPI

FastAPI 是 Python 高性能 Web 框架，核心优势是类型注解、自动文档、Pydantic 校验和原生 async 支持。

本项目用法：

- `@app.get`、`@app.post` 定义 API。
- Pydantic 模型定义请求和响应。
- `Depends(get_current_user)` 做登录依赖注入。
- `BackgroundTasks` 做后台推荐池补充。
- `lifespan` 在应用启动时构建 LangGraph。
- `CORSMiddleware` 允许前端访问后端。

面试可讲点：

- FastAPI 的请求参数、响应模型会自动校验和序列化。
- async 接口适合 IO 密集任务，例如数据库、Redis、LLM API。
- 同步数据库查询通过 `asyncio.to_thread` 放到线程里，避免阻塞事件循环。
- 生产环境可以用 Uvicorn/Gunicorn 多 worker 部署。

### 4.3 LangGraph

LangGraph 是 LangChain 生态中的状态图编排框架，适合把复杂 LLM 应用拆成多个节点，并控制节点之间的依赖、分支和状态传递。

核心概念：

- State：整个流程共享的状态对象，本项目用 `TypedDict` 定义 `PipelineState`。
- Node：处理状态的函数，例如 `init_node`、`inventory_node`。
- Edge：节点之间的流转关系。
- Conditional Edge：条件分支，例如命中缓存走 `serve_cache`，否则走 `compute`。
- END：流程结束节点。
- `ainvoke`：异步执行图。

本项目用法：

```text
StateGraph(PipelineState)
  add_node("init", init_node)
  add_conditional_edges("init", route_after_init, ...)
  add_edge("parallel_phase1", "rerank")
  add_edge("rerank", "inventory")
  add_edge("inventory", "marketing_copy")
  add_edge("marketing_copy", "save_cache")
  add_edge("save_cache", "aggregate")
```

为什么用 LangGraph：

- 推荐链路有明确阶段和状态传递。
- 可以清晰表达缓存分支和计算分支。
- 后续售前/售后需要更复杂分支、人工接管和政策检查，LangGraph 扩展性更强。
- 比手写一长串 if/else 更容易维护和画图解释。

### 4.4 Multi-Agent

Multi-Agent 是把一个复杂任务拆成多个职责单一的智能体。每个 Agent 负责一类能力，例如画像、推荐、库存、文案。

为什么不用单 Agent：

- 单 Agent 需要同时理解用户画像、商品库、库存规则、文案合规，Prompt 容易变长。
- 工具太多时，模型选择工具的准确率下降。
- 不同任务可以独立开发、测试、缓存和降级。
- 专业 Agent 更容易扩展，例如以后加入售前导购 Agent 和售后工单 Agent。

本项目更接近 Supervisor/Workflow 模式：

- 不是让 Agent 自由聊天交接。
- 而是由 LangGraph/Supervisor 控制执行顺序。
- 好处是流程可控、结果可追踪、适合工程落地。

### 4.5 RAG

RAG 是 Retrieval-Augmented Generation，检索增强生成。它先从知识库检索相关文档，再把文档作为上下文交给 LLM 生成答案。

标准流程：

```text
文档收集 -> 文档切分 -> Embedding -> 向量库 -> 用户问题检索 -> 重排 -> Prompt 注入证据 -> LLM 生成 -> 答案校验
```

当前项目状态：

- 当前代码没有真正调用 Milvus 或向量库。
- `settings.py` 中保留了 Milvus 配置。
- `docker-compose.yml` 中 Milvus 被注释，并标注当前未使用。
- 当前推荐使用 MySQL 召回 + 规则/LLM 重排。

如何加入 RAG：

- 推荐模块：把商品详情、商品标签、用户评价摘要做 embedding，用户请求先检索相似商品，再交给 LLM 重排。
- 售前模块：把商品说明、FAQ、优惠规则、售卖政策放入知识库，回答用户购买前问题。
- 售后模块：把退换货政策、保修规则、物流赔付规则放入知识库，辅助售后决策 Agent。

面试回答：

```text
当前实现里推荐召回主要基于 MySQL，RAG 是我预留的扩展方向。真正接入 RAG 时，我会把商品详情、FAQ 和政策文档切分成 chunk，生成 embedding 后写入向量库。售前问答和售后政策判断都很适合用 RAG，因为这两类任务需要基于明确知识回答，不能让模型凭空编。
```

### 4.6 Prompt Engineering

Prompt Engineering 不是简单写提示词，而是设计输入、输出、约束、示例、解析和兜底。

本项目使用方式：

- 用户画像 Agent：System Prompt 强制输出固定 JSON。
- 商品重排 Agent：输入用户画像和候选商品，要求只输出商品 ID JSON 数组。
- 文案 Agent：根据用户分群选择不同系统提示词，要求输出 `[{product_id, copy}]`。
- 输出解析：处理模型返回 Markdown 代码块的情况。
- 合规检查：对文案里的敏感词进行替换。

常见技巧：

- 角色设定：告诉模型“你是电商推荐排序专家”。
- 明确任务：说明输入是什么、输出是什么。
- 结构化输出：要求 JSON，方便程序解析。
- 限制范围：只允许从候选商品 ID 中选择。
- 错误兜底：解析失败时走规则排序或空文案。
- 模板路由：不同用户分群使用不同文案模板。

### 4.7 Redis

Redis 是内存数据库，适合缓存、计数、队列和实时特征。

本项目使用：

- 推荐池：List。
- 已曝光商品：Set。
- 消费计数：String。
- pipeline 批量读写。
- TTL 自动清理过期用户数据。

Feature Store 设计：

- `FeatureStore` 中使用 Sorted Set 记录行为。
- key 示例：`behavior:{user_id}:view`。
- score 是时间戳。
- `zrangebyscore` 查询最近 1 小时、24 小时、7 天行为。

面试可讲：

- Sorted Set 适合时间窗口统计。
- Set 适合去重。
- List 适合按顺序消费推荐池。
- TTL 防止缓存无限增长。

### 4.8 MySQL + SQLAlchemy

MySQL 承担业务主数据和缓存持久层。

本项目 MySQL 亮点：

- 商品、库存分表，推荐时 join 库存。
- users 表存画像字段，包括 JSON 类型的 segments、preferred_categories、rfm_score。
- cache 表存画像缓存、首页推荐缓存、文案缓存。
- 实验表设计完整，虽然当前运行时实验引擎主要在内存中。
- 商品查询有类目、品牌、价格、库存、活跃类目索引。

SQLAlchemy 用法：

- `create_engine` 创建连接池。
- `pool_pre_ping=True` 避免连接失效。
- `pool_recycle=1800` 定期回收连接。
- `text()` 写原生 SQL。
- `.mappings().all()` 获取 dict-like 行结果。

### 4.9 A/B Testing

A/B 测试用于比较不同策略效果。

本项目：

- 用 MD5 哈希分桶保持用户分组稳定。
- 支持注册自定义实验。
- 支持记录指标并聚合均值、标准差、最小值、最大值。
- 支持 Thompson Sampling 动态调流。

面试重点：

- 一致性：同一用户在同一实验里始终进同一组。
- 正交性：不同实验用 `user_id:experiment_id` 分桶。
- 指标：CTR、CVR、GMV、停留时长、投诉率都可以记录。
- 动态调流：Thompson Sampling 比固定 50/50 更快把流量给效果好的组。

### 4.10 Docker 和 Nginx

项目支持 Docker Compose。

服务：

- `api`：FastAPI 后端。
- `redis`：推荐池和缓存。
- `mysql`：业务数据库。
- `frontend`：Vue 构建后由 Nginx 托管。
- Milvus 配置保留但当前注释未启用。

Nginx：

- `/` 返回前端静态页面。
- `/api/` 反向代理到 `api:8000`。
- 这样前端生产环境不需要写死后端地址。

## 5. 面试可能问题和回答

### Q1：这个项目到底做了什么？

答：

```text
这是一个多 Agent 电商推荐系统。用户登录后，前端请求推荐接口，后端基于用户画像、商品库、库存和营销文案生成个性化推荐。核心是用 LangGraph 编排 4 个 Agent：用户画像 Agent、商品推荐 Agent、库存 Agent 和营销文案 Agent。系统还做了 MySQL/Redis 缓存、推荐池、A/B 实验和 Vue 前端展示。
```

### Q2：为什么选择多 Agent，而不是一个大 Prompt？

答：

```text
因为推荐链路里有多个职责差异很大的任务：画像、召回排序、库存校验、文案生成。放在一个 Prompt 里会导致上下文太长、职责混乱、难以缓存和降级。拆成多个 Agent 后，每个 Agent 的输入输出更清晰，也能独立做缓存、重试、指标统计和后续扩展。
```

### Q3：为什么用 LangGraph？

答：

```text
推荐流程不是简单的一问一答，而是有状态、有分支、有多个节点依赖。LangGraph 可以把流程定义成状态图，例如 init 后根据缓存命中情况选择 serve_cache 或 compute，compute 里再执行画像、召回、重排、库存和文案节点。相比手写大量 if/else，LangGraph 更容易维护和扩展，也方便后续加入售前、售后这种更复杂的业务流程。
```

### Q4：当前推荐流程是怎样的？

答：

```text
前端请求 /api/v1/me/recommendations。如果是搜索或分类，后端直接查 MySQL，因为这是确定性的筛选任务。如果是全部推荐，后端优先从 Redis 推荐池取商品。推荐池不够时，调用 LangGraph：先做实验分组和缓存判断，再并行执行画像读取和商品召回，然后根据实验配置做规则或 LLM 重排，之后查库存过滤缺货商品，最后生成或读取营销文案，保存缓存并返回结果。
```

### Q5：你的 LangGraph 里面哪些地方并行？

答：

```text
当前 graph.py 里并行的是 parallel_phase1，也就是用户画像节点和商品召回节点并行。画像节点可能查缓存或调用 LLM，商品召回节点查 MySQL，这两个任务互不依赖，所以可以并行。后面的重排、库存、文案有先后依赖，因此当前实现是串行的。旧版 supervisor.py 体现了相同的编排思想，可以进一步把某些互不依赖的步骤并行化。
```

### Q6：为什么分类和搜索不走 Agent？

答：

```text
分类和关键词搜索是确定性强、成本低的数据库查询，如果也交给 Agent，会增加延迟和不确定性。所以我把搜索/分类和首页推荐解耦：用户明确搜索时直接查 MySQL，用户浏览首页全部推荐时才走 Agent 链路。这也是工程上的成本和效果平衡。
```

### Q7：商品推荐 Agent 的召回策略是什么？

答：

```text
当前实现主要是 MySQL 召回。fetch_products 会按 is_active、类目、搜索词、排除 ID 等条件过滤，再按偏好类目、库存可用性、商品评分和更新时间排序。召回后进入规则重排或 LLM 重排，并做类目打散，避免推荐结果过于单一。
```

### Q8：LLM 重排怎么做？

答：

```text
我把用户画像中的分群、偏好类目和价格区间，以及候选商品的 ID、名称、类目、价格、库存、评分和标签拼成 Prompt。模型只允许返回商品 ID 的 JSON 数组。解析成功后按模型返回顺序组装商品，解析失败就回退到原始候选顺序或规则排序。
```

### Q9：如何控制 LLM 幻觉？

答：

```text
第一，重排时只给候选商品，并要求只返回候选商品 ID。第二，程序会校验模型返回的 ID 是否在候选集里，不在就忽略。第三，要求 JSON 输出并做解析失败兜底。第四，文案生成后还有敏感词过滤。也就是说模型只负责排序和表达，不直接决定不存在的业务数据。
```

### Q10：用户画像怎么生成？

答：

```text
画像 Agent 会收集用户上下文或实时行为特征，然后通过 LLM 输出结构化 JSON，包括用户分群、偏好类目、价格区间、RFM 分数和实时标签。如果已有画像缓存，会优先读缓存；如果 LLM 没有生成有效画像，会从 users 表里读取已存在的画像字段兜底。
```

### Q11：RFM 是什么？

答：

```text
RFM 是用户价值分析模型。R 是 Recency，表示最近一次消费距今多久；F 是 Frequency，表示一段时间内购买频率；M 是 Monetary，表示消费金额。RFM 可以帮助判断用户是不是高价值、活跃、价格敏感或流失风险用户。在本项目中，RFM 是用户画像的一部分，会影响推荐和文案模板选择。
```

### Q12：库存 Agent 为什么重要？

答：

```text
推荐系统如果只按兴趣排序，可能会推荐缺货商品，用户体验很差。库存 Agent 会批量查询 inventory 表，过滤不可售商品，并输出低库存预警和限购策略。即使首页推荐命中缓存，也会重新校验库存，避免缓存商品已经缺货。
```

### Q13：营销文案怎么个性化？

答：

```text
文案 Agent 会根据用户分群选择不同 Prompt 模板。新用户突出欢迎和新人优惠，高价值用户突出品质感和尊享感，价格敏感用户突出性价比，流失风险用户突出召回和专属优惠。LLM 输出 product_id 和 copy 的 JSON 数组，后端解析后做敏感词替换并缓存。
```

### Q14：Prompt Engineering 在项目里体现在哪里？

答：

```text
主要体现在三点：第一是结构化输出，例如画像和文案都要求 JSON；第二是模板路由，不同用户分群用不同文案风格；第三是输出后处理，比如解析 Markdown 代码块、过滤非法商品 ID、替换广告法敏感词。Prompt 不是孤立的文本，而是和程序解析、校验、降级结合起来的。
```

### Q15：Redis 推荐池为什么这样设计？

答：

```text
用户在首页不断加载更多时，如果每一页都实时调用 LangGraph 和 LLM，延迟和成本都会很高。所以我设计了推荐池：一次生成较多商品放进 Redis List，每次请求从头部取一部分；已展示商品放进 Set，后续召回时排除；消费到一定数量后后台补池。这样既减少重复推荐，又降低实时计算压力。
```

### Q16：推荐池为什么不用 MySQL？

答：

```text
推荐池是高频读写、短生命周期的数据，用 Redis 更合适。List 适合顺序弹出或切片，Set 适合已看商品去重，TTL 可以自动清理。MySQL 更适合持久化业务数据和可审计缓存，比如首页推荐缓存和文案缓存。
```

### Q17：首页推荐缓存和推荐池有什么区别？

答：

```text
首页推荐缓存存在 MySQL，按 cache_key 缓存一次推荐结果和文案，主要是避免同样上下文重复计算。推荐池存在 Redis，是面向用户连续分页体验的消费队列，会维护已看商品和消费进度。缓存是复用一次结果，推荐池是管理一批待展示结果。
```

### Q18：A/B 实验怎么保证同一用户不乱跳组？

答：

```text
用 MD5(user_id + experiment_id) 对 bucket_count 取模。同一用户和同一实验 ID 得到的 bucket 固定，因此每次都会分到同一组。不同实验使用不同 experiment_id，所以分桶互不影响。
```

### Q19：Thompson Sampling 是什么？

答：

```text
Thompson Sampling 是多臂老虎机算法。每个实验组维护一个 Beta 分布，成功次数越多，采样值越可能更高。每次分配流量时从各组分布里采样，选采样值最高的组。它能在探索和利用之间平衡，比固定 50/50 A/B 更快把流量倾斜到效果好的策略。
```

### Q20：当前项目是否真正用了 RAG？

答：

```text
当前推荐主链路还没有接入真正的向量库 RAG，主要是 MySQL 召回和 LLM 重排。项目保留了 Milvus 配置，RAG 是我设计的扩展方向。后续可以把商品详情、FAQ、评价摘要和平台政策做 embedding，接入向量库，用于商品语义召回、售前问答和售后政策检索。
```

### Q21：如果让你现在加 RAG，你会怎么做？

答：

```text
我会先定义知识源：商品详情、规格参数、FAQ、优惠政策、退换货政策。然后做文档切分和 embedding，写入 Milvus 或 FAISS。请求进来后，根据用户问题检索 TopK 文档，再做 rerank，把证据片段放入 Prompt，要求模型只基于证据回答。最后返回答案和引用来源，便于排查和前端展示。
```

### Q22：FastAPI 里为什么用 `asyncio.to_thread`？

答：

```text
后端接口是 async 的，但 SQLAlchemy 当前查询是同步阻塞的。如果直接在 async 函数里执行同步数据库查询，会阻塞事件循环，影响其他请求。因此我用 asyncio.to_thread 把同步查询放到线程池执行，避免卡住主事件循环。
```

### Q23：BaseAgent 做了什么？

答：

```text
BaseAgent 是所有 Agent 的基类，使用模板方法模式。子类只实现 _execute，公共的 run 方法负责记录耗时、执行重试、捕获异常和返回降级结果。这样重试和错误处理逻辑不用在每个 Agent 里重复写。
```

### Q24：项目里的重试是几次？

答：

```text
BaseAgent 默认 max_retries 是 2，tenacity 的 stop_after_attempt(2) 表示最多尝试 2 次。等待策略是指数退避，初始 0.5 秒，最大 4 秒。这里要注意 timeout 字段目前主要是配置保留，代码里没有用 asyncio.wait_for 强制超时，如果生产化我会补上这一层。
```

### Q25：项目有哪些降级策略？

答：

```text
画像 Agent 失败时可以从 users 表读取画像兜底；商品重排解析失败时回退到原始候选或规则排序；库存查不到时使用 product.stock；文案解析失败时返回空文案，前端会展示商品描述；缓存命中但库存过滤后为空时，会退回缓存商品列表的一部分。
```

### Q26：前端登录态怎么处理？

答：

```text
登录成功后后端返回 access_token，前端存入 localStorage。之后 apiFetch 每次请求会自动加 Authorization: Bearer token。App.vue 初始化时检查 localStorage，如果有 token 就调用 /api/v1/auth/me 恢复用户信息，失败则清除 token 并回到登录页。
```

### Q27：token 是 JWT 吗？

答：

```text
不是标准 JWT，是轻量自定义 HMAC token。结构是 payload.signature，payload 里有 sub、exp、iat，signature 使用 HMAC-SHA256 计算。生产环境更推荐标准 JWT 库和更完善的密钥管理，但这个实现足够演示鉴权流程。
```

### Q28：数据库表为什么用了 JSON 字段？

答：

```text
用户分群、偏好类目、最近浏览、RFM、商品标签这些字段结构灵活，适合 JSON 存储。比如 preferred_categories 是数组，rfm_score 是对象。这样可以快速迭代画像字段，不需要频繁改表。但高频过滤字段，比如 category、price、stock，仍然放成普通列并建索引。
```

### Q29：商品类目筛选是怎么做的？

答：

```text
前端有 electronics、clothing、food、home、beauty 等大类。后端 fetch_products 中维护了 category_map，把前端大类映射到中文细分类目，比如 electronics 对应手机、家电、电脑、摄影、平板等，再用 SQL 的 IN 过滤。
```

### Q30：为什么文案要缓存？

答：

```text
文案生成是 LLM 调用，成本和延迟都比较高。同一个商品在同一种用户分群模板下，短期内文案可以复用，所以我用 marketing_copy_cache 按 template_key 和 product_id 缓存，TTL 14 天。这样翻页或重复访问时不需要重复生成。
```

### Q31：如果用户一直加载更多，如何避免重复商品？

答：

```text
Redis 的 seen Set 会保存已展示 product_id。补池时会把 seen 传给 RecommendationRequest 的 exclude_ids，fetch_products 查询时用 NOT IN 排除这些商品。这样同一个用户连续浏览时重复率会降低。
```

### Q32：项目的性能瓶颈在哪里？

答：

```text
主要瓶颈是 LLM 调用和同步数据库查询。优化手段包括：画像缓存、首页推荐缓存、文案缓存、Redis 推荐池、数据库索引、批量查库存、后台补池。进一步优化可以加入连接池监控、异步数据库驱动、流式返回、模型结果缓存和多副本部署。
```

### Q33：怎么监控这个系统？

答：

```text
当前 MetricsCollector 是内存指标收集器，记录 Agent 调用次数、成功率、平均延迟和最近错误。生产化可以接 Prometheus，把 agent_latency、agent_success_total、recommendation_latency、cache_hit_rate、llm_token_cost、ctr、cvr 等指标暴露出去，再用 Grafana 展示。
```

### Q34：如果 LLM API 挂了怎么办？

答：

```text
画像可以从 users 表兜底，商品排序可以走规则重排，文案可以返回商品描述或通用模板。核心原则是 LLM 增强体验，但不能让 LLM 故障导致整个推荐接口不可用。
```

### Q35：售前模块怎么实现？

答：

```text
售前模块我会做成独立的 presale_graph。先由意图 Agent 判断用户是问参数、对比、预算推荐还是优惠库存。商品咨询走商品知识 RAG，对比问题走对比 Agent，预算问题复用推荐和预算匹配，优惠库存问题查促销和库存服务。最后由回复生成 Agent 汇总，并经过合规 Agent 防止夸大宣传。
```

### Q36：售后模块怎么实现？

答：

```text
售后模块会做成 aftersale_graph。流程是售后意图识别、订单查询、物流查询、政策 RAG、退款退货决策、情绪风险识别、工单创建或人工接管、回复生成。售后不能让 LLM 凭空决定是否退款，必须基于订单状态和政策证据做结构化决策。
```

### Q37：售前和推荐有什么区别？

答：

```text
推荐是系统主动给用户商品，目标是提升点击和转化；售前是用户提出问题，系统需要基于商品知识和政策准确回答。推荐更偏排序和个性化，售前更偏 RAG 问答、商品对比和购买决策辅助。
```

### Q38：售后为什么更适合 LangGraph？

答：

```text
售后流程有明显分支：查物流、退款、退货、换货、投诉、发票等，而且有些节点需要人工接管。LangGraph 可以把这些分支和状态保存下来，必要时在人工节点暂停，后续继续执行，非常适合这种有状态业务流程。
```

### Q39：如果面试官问“售前/售后代码在哪里”怎么办？

推荐回答：

```text
当前仓库我优先完整落地了推荐主链路，售前和售后是同构的扩展设计，还没有放进当前代码。我的设计已经拆到了 Agent、Graph、数据表和接口层，真正实现时可以复用现有 BaseAgent、FastAPI 路由、RAG 服务和用户/商品/库存数据。
```

不要硬说已经实现，否则面试官让你打开代码会非常被动。

### Q40：这个项目最大的难点是什么？

答：

```text
最大难点是把 AI 生成能力和传统业务系统结合起来。比如推荐结果不能只靠 LLM，还要经过商品库召回、库存过滤、缓存复用和结果校验。LLM 输出也不是直接返回给用户，而是要做 JSON 解析、ID 校验、敏感词过滤和降级处理。这个项目让我理解到 AI Agent 应用的核心不是调用模型，而是把模型放进可控、可观测、可降级的工程链路里。
```

## 6. 面试前速记清单

- 项目主线：Vue 前端 + FastAPI 后端 + LangGraph 推荐链路。
- 实际实现：推荐模块、登录鉴权、推荐池、缓存、A/B 实验、指标接口。
- Agent 数量：4 个，画像、推荐、库存、文案。
- 推荐入口：前端主要调 `/api/v1/me/recommendations`。
- 当前主编排文件：`python/orchestrator/graph.py`。
- 旧版备用编排：`python/orchestrator/supervisor.py`。
- 商品召回：当前是 MySQL，不是 Milvus。
- RAG：当前未真正接入，作为售前/售后和语义召回扩展方向。
- Redis：推荐池 List、已看 Set、消费计数器；FeatureStore 设计里有 Sorted Set。
- MySQL：商品、库存、用户、缓存、实验等表。
- Prompt：结构化 JSON 输出、模板路由、解析兜底、敏感词过滤。
- A/B：MD5 一致性哈希分桶，Thompson Sampling 已实现可扩展。
- 售前/售后：面试说设计方案，不要说当前仓库已完整实现。

