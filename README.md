# 数据价值推理引擎 · inference（data_value_inference）

输入一份数据字段清单，推理每个字段的潜在业务价值，以及多个字段组合后能支撑的新业务场景。后端是 FastAPI 服务：先用 YAML 规则给字段打标签、生成组合候选，再通过大模型网关（默认 `mock`，可切换到 OpenAI 兼容接口）输出严格 JSON，并做 Schema 校验。

当前是 MVP 后端骨架，前端尚未开始，审核接口为占位实现。默认分支的代码**目前无法直接启动**，原因见下文“已知问题”。

## 目录导航

| 路径 | 内容 |
| --- | --- |
| [`backend/app/main.py`](backend/app/main.py) | FastAPI 应用，路由挂在 `/api/v1` |
| [`backend/app/api/`](backend/app/api) | 接口：`routes_health.py`、`routes_jobs.py`、`routes_reviews.py` |
| [`backend/app/core/`](backend/app/core) | 配置（`config.py`，读取 `.env`）和统一错误 |
| [`backend/app/db/session.py`](backend/app/db/session.py) | SQLAlchemy 异步引擎与会话（默认 SQLite `./dev.db`，可换 PostgreSQL） |
| [`backend/app/models/`](backend/app/models) | 表模型：任务、原始字段、推理结果等 |
| [`backend/app/schemas/`](backend/app/schemas) | 请求与响应模型 |
| [`backend/app/services/`](backend/app/services) | 字段解析、规则引擎、大模型网关、推理编排、结果校验 |
| [`backend/app/rules/`](backend/app/rules) | `value_tags.yaml`（字段标签规则）、`combination_rules.yaml`（组合规则） |
| [`backend/app/prompts/`](backend/app/prompts) | 系统提示词、用户提示词模板和输出 JSON Schema（v1） |
| [`frontend/README.md`](frontend/README.md) | 前端占位说明（计划使用 Vue 3 + TypeScript + Vite） |
| [`run_dev.sh`](run_dev.sh) | 开发启动脚本：`uvicorn app.main:app --reload --port 8080` |
| [`.env.example`](.env.example) | 环境变量示例 |
| `alembic.ini` | 迁移配置占位，尚无迁移脚本 |

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 服务状态 |
| GET | `/api/v1/health` | 健康检查 |
| POST | `/api/v1/jobs` | 创建任务：`{name, input_type, raw_input, goals}` |
| GET | `/api/v1/jobs` | 任务列表 |
| GET | `/api/v1/jobs/{job_id}` | 任务详情 |
| POST | `/api/v1/jobs/{job_id}/infer` | 运行推理 |
| POST | `/api/v1/reviews` | 人工审核（占位，固定返回 `knowledge_updated=false`） |

## 本地运行

需要 Python 3.10 及以上。`pyproject.toml` 未声明包目录，`pip install -e .` 会失败，请直接安装依赖：

```bash
python -m venv .venv
source .venv/bin/activate
pip install fastapi "uvicorn[standard]" pydantic pydantic-settings "SQLAlchemy[asyncio]" asyncpg aiosqlite httpx PyYAML
bash run_dev.sh   # 监听 0.0.0.0:8080
```

启动后访问 `http://127.0.0.1:8080/docs` 查看 OpenAPI 文档。`LLM_PROVIDER=mock` 时不调用外部模型。

## 已知问题

以下问题存在于当前默认分支，修复前服务无法完整运行：

1. `backend/app/services/field_parser.py` 中 `SEPARATORS` 正则字符串含未转义的换行，导入时报 `SyntaxError`，服务无法启动。
2. `.env.example` 中的 `APP_ENV` 与配置字段（`env`）不对应；直接复制为 `.env` 后，配置加载会报 `Extra inputs are not permitted`。
3. 代码中没有建表或迁移步骤，全新数据库上 `POST /api/v1/jobs` 会因缺少 `inference_jobs` 表返回 500。
4. 仓库没有测试用例。

## 数据安全

`.env`、本地数据库文件（`*.db`、`*.sqlite`）、`uploads/`、`exports/` 和日志均已被 `.gitignore` 忽略。不要提交模型密钥或真实业务字段清单。
