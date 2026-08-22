# 受控模型能力生产运行手册

## 当前结论

代码路径和隔离运行时已经具备，但四个 profile 和全部模型均为 `blocked`，所有功能开关
默认关闭。候选栈除了 MPL-2.0 传递依赖外，经典 profile 的实际 NumPy/SciPy/
scikit-learn Linux wheel 还附带 GPL runtime exception/LGPL 组件声明。严格政策无例外时，
不得启动 worker、下载权重、用于实验或构建发行镜像。历史合成 smoke 只证明代码链路。

## 组件边界

```text
Web/API (现有环境)
  -> model_runs / causal_runs (短事务排队)
  -> champion worker / challenger worker / causal worker (独立 Python 3.11)
  -> evidence_artifacts 元数据 + 只追加文件存储
  -> Agent 仅消费经过 Schema 校验的结构化证据
```

worker 每次只在抢占、心跳和完成时持有数据库事务；模型拟合与因果估计不持有事务。
PostgreSQL 使用 `FOR UPDATE SKIP LOCKED`，SQLite 只用于单 worker 测试。

## 上线前置

当前没有模型上线动作。以下前置只适用于未来经过审批的新治理 revision：

1. 执行 Alembic `8b7c6d5e4f3a`；只新增三张表和索引。
2. 为 contract、evidence、model artifact 配置三个独立绝对路径。contract/model 只读挂载，
   evidence 写入挂载。
3. 只为未阻断 profile 提升制品。当前禁止下载 TabICL/TabDPT 权重；未来如获全部相关
   许可证例外，才可使用 `promote_model_artifact.py --accept-network-download` 在维护窗口下载
   固定 revision，并核对大小和 SHA-256。worker 运行时保持 `HF_HUB_OFFLINE=1`。
4. 在目标环境执行 `model_governance.py profile <profile>` 和供应链检查。
5. GPU profile 当前同时受许可证和硬件门禁阻断；两者解除后才运行 `gpu_preflight.py`、
   生成实际 SBOM 并产生新的审批记录。
6. 配置明确的 `MODEL_OPERATOR_USERS`；内部 API 仍要求登录用户且只向 operator 开放。
7. 三个已创建 CPU 审计环境都必须携带对应的
   `third_party/model_governance/distribution_licenses/<profile>/`；检查器会核对所有 lock
   组件、review 状态和许可证文件哈希。未来发行 profile 还必须完成全量 SPDX 精确
   白名单与复核元数据，`unreviewed` bundle 只能证明原始文件已收集，不能获得运行授权。

## 开关顺序

默认值全部为 false：

```text
MODEL_CAPABILITIES_ENABLED
PREDICTIVE_CHAMPION_ENABLED
TABULAR_CHALLENGER_ENABLED
MODEL_SHADOW_ENABLED
CAUSAL_CAPABILITIES_ENABLED
```

当前禁止打开任何模型开关。四个 profile 即使误开也会失败关闭。只有新治理 revision
解除对应阻断并取得 `evaluation_approved` 后，才从 evaluation 开始；
`production_approved` 之前 API 会拒绝 production 请求。

## 运行命令

```bash
python scripts/model_governance.py validate
python scripts/check_model_supply_chain.py
```

所有 `run_model_worker.py --profile ...` 当前都预期返回治理阻断，不是可运行命令。

生产部署使用 `deploy/model-workers/` 下独立 Dockerfile。基础镜像固定为 Linux amd64
manifest digest，进程以 UID 10001 运行。阻断 profile 不构建发行镜像。GPU 镜像入口在
未来启用时仍须先做 CUDA、显存、profile 和四个权重哈希的失败关闭检查，其中 TabDPT
1.1 仅用于与推荐的 1.2 交叉核验，不是生产 fallback。

## 评测重跑

许可证阻断解除后，同一冻结合同至少创建两个 `replicate_id` 不同的内部 model run。外层 split 保持不变，
模型随机种子按 replicate 隔离；证据比较同时报告 XGBoost 明确默认配置
`xgboost-cpu-default` 和预算内固定配置 `xgboost-cpu`。配对 bootstrap 单元来自合同的
entity/group/time block。

## 监控与告警

- `/api/v1/internal/model-capabilities/status` 返回各状态运行数和治理 fingerprint。
- worker 记录成功、失败、心跳拒绝；`STALE_WORKER_RETRY` 和
  `STALE_WORKER_EXHAUSTED` 必须告警。
- 监控任务成功率、队列深度/延迟、运行时长和重试率。
- 监控 CPU/RAM/GPU/VRAM、OOM、模型加载时延/失败率和缓存命中率。
- 监控 Schema 违规、缺失值变化、新类别、prediction/feature PSI、calibration、延迟标签
  真实效果退化和分群差距。
- 监控 champion/challenger 分歧、因果识别/反驳/敏感性失败率、Agent 因果措辞守卫命中、
  权重哈希、镜像 digest 和许可证 catalog 漂移；任一超过治理阈值即停止 canary 扩量。
- 每个证据文件保存 SHA-256、大小、policy revision、来源 run 和不可变 URI；数据库只存
  元数据，不存大型预测或模型制品。
- `POST /api/v1/internal/model-capabilities/monitor` 接收经 operator 授权的聚合监控值。
  critical alert 且 `auto_rollback=true` 时，会启用项目级持久 kill switch 并取消在途作业。
- `POST /api/v1/internal/model-capabilities/rollback` 可手工停止 champion、challenger、
  causal 或全部 scope；`resume` 只解除新任务门禁，不恢复已取消作业。
- worker 在同一事务中提交证据元数据和 `succeeded` 状态，并用 run 行锁与 rollback
  串行化。Agent 只读取当前 policy revision 和 catalog fingerprint 下来源为
  `succeeded + production` 的证据；取消、失败、evaluation、shadow 或旧 catalog run 的
  artifact 即使残留在审计表中也不会进入上下文。
- 因果人工确认前，先读取内部 `gate-03-snapshot`，把指定 `simulation_run_id` 和返回的
  `snapshot_sha256` 一并提交；simulation 内容或版本变化会使确认失败，不能用项目内任意
  一次成功 simulation 代替对应快照。

## 回滚

1. 调用内部 rollback 入口启用对应 scope 的 kill switch，再关闭部署层
   `TABULAR_CHALLENGER_ENABLED`、`CAUSAL_CAPABILITIES_ENABLED`；按需关闭 champion 和
   总开关。
2. rollback 会把 queued/running run 标记为 `cancelled_by_rollback` 并撤销 worker 所有权；
   worker 的 attempt fencing 会阻止迟到结果提交。
3. 保留三张表和证据文件作为审计。API/worker 回滚不要求数据库 downgrade。
4. 只有确认无需新增审计数据、完成备份并由数据库负责人批准后，才 downgrade 到
   `7a6b5c4d3e2f`；该操作会删除新增记录。

## 已知未完成的生产验收

- 全部 model runtime 均被严格许可证政策阻断；业务数据和性能评测不是当前第一阻塞项。
- classic profile 的实际 wheel 含 GPL runtime exception/LGPL 组件声明；候选/因果 profile
  另含 MPL-2.0 传递依赖。
- 本机无法验证 GPU、显存、CUDA 性能和 GPU 实际 SBOM；该 profile 也受许可证阻断。
- 迁移验证曾因 `.env` 的 `DB_*` 优先级误连已配置 PostgreSQL 并执行一次
  upgrade/downgrade/upgrade。三张新增表核查为 0 行且数据库在 head；已增加
  `DVI_MIGRATION_DATABASE_URL` 隔离 Alembic 目标。仍需完成数据库审计，并在有备份的
  专用测试库复验。

## Alembic 目标隔离

应用连接仍按完整 `DB_*` 优先、其次 `DATABASE_URL`。迁移测试不得只覆盖
`DATABASE_URL`；必须显式设置：

```bash
DVI_MIGRATION_DATABASE_URL=sqlite+aiosqlite:////tmp/dvi-migration.db alembic upgrade head
```

生产迁移时该变量必须是经审批的专用数据库 URL。执行前先核对目标、备份和当前 revision；
不要在未确认数据保留策略时运行 downgrade。
