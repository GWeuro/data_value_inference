# 数据价值诊断工作台原型实现计划

版本：V0.1  
日期：2026-07-03  
项目：data_value_inference  
范围：将 `00_raw/唯识科技/数据价值引擎/docs/prototype/pages` 下的 P01-P15 HTML 原型落地到当前 Vue + FastAPI 工程

## 1. 背景与依据

本计划基于以下材料整理：

- `../repo_readme_for_ai.md`
- `00_raw/产品全套手册/05_PRD_产品需求文档.md`
- `00_raw/产品全套手册/08_信息架构与功能架构.md`
- `00_raw/产品全套手册/09_原型图说明.md`
- `00_raw/产品全套手册/16_技术实现方案.md`
- `00_raw/产品全套手册/22_common与inference架构产品设计说明.md`
- `00_raw/唯识科技/数据价值引擎/第一阶段产品经理交付包/00_README.md`
- `00_raw/唯识科技/数据价值引擎/第一阶段产品经理交付包/01_产品设计总说明.md`
- `00_raw/唯识科技/数据价值引擎/第一阶段产品经理交付包/02_用户角色与权限说明.md`
- `00_raw/唯识科技/数据价值引擎/docs/prototype/pages/P01-P15`
- `00_raw/唯识科技/数据价值引擎/docs/prototype/reviews/阶段C_Streamlit可实现性审查报告.md`
- `00_raw/唯识科技/数据价值引擎/docs/prototype/reviews/阶段C_原型验收走查报告.md`
- `data_value_common` 项目 README 与当前 `data-value-common` 本地依赖
- 当前仓库 `frontend/src`、`backend/app`、`pyproject.toml`

核心判断：

1. 当前仓库已经采用 Vue 3 + Vite + FastAPI，不建议再回到 Streamlit。
2. HTML 原型应作为页面规格和验收依据，不应直接复制成静态页面。
3. 当前前端已经有 P01、P02 和 P03-P15 的单文件工作台壳子，下一步应重构为可维护页面和组件。
4. `data_value_common` 已作为后端 Python 依赖接入，前端不应直接依赖 common。
5. 第一阶段产品中心对象是 `OpportunityCard`，不是单纯字段推理结果。

## 2. 产品实现边界

### 2.1 必须实现的产品口径

第一阶段工作台用于支撑唯识科技内部交付团队完成真实诊断交付。

主链路：

```text
创建项目
-> 录入业务简报
-> 导入字段/系统清单
-> 字段标签审核
-> 业务对象映射
-> 生成并审核机会卡片
-> 数据缺口分析
-> 价值区间估算
-> 规则型情景模拟
-> 报告准入与导出
-> 资产回写与版本化
```

必须保留的机制：

- 四个人工闸门：字段/对象、机会卡片、价值假设、报告/资产。
- LLM 降级：关闭或失败时，规则 + 人工流程仍可继续。
- 商务只读：只展示已确认、允许对外内容。
- Review 留痕：确认、驳回、编辑、回滚、请求补充均追加不可变记录。
- 报告准入：客户版报告只能包含已确认内容。
- 资产回写：项目结束后形成资产增量清单，由人工确认后版本化。

### 2.2 暂不实现的范围

第一阶段不做：

- 客户自助 SaaS。
- 多租户复杂 RBAC。
- 实时数据接入和 ETL。
- 大屏、知识图谱可视化和复杂拖拽。
- 图数据库和 pgvector。
- 自动机器学习、自动因果发现、统计型 do-calculus 因果推理。
- 客户自助规则配置。
- 前端直接调用 LLM 或 common Python 包。

## 3. 技术架构

### 3.1 当前技术基线

当前工程已经具备：

- 前端：Vue 3 + TypeScript + Vite。
- 后端：FastAPI + SQLAlchemy async + Pydantic。
- 本地数据库：SQLite dev.db，后续可切 PostgreSQL。
- 公共组件库：`data-value-common @ file:///home/gawain/projects/data_value_common/03_code/app`。
- 已有后端模块：`field_parser`、`rule_engine`、`scenario_loader`、`llm_gateway`、`result_validator`、`inference_workflow`。
- 已有 API：auth、jobs、reviews、fields、health。

### 3.2 目标架构

```text
frontend
  -> FastAPI public API
      -> application services
          -> inference workflow
          -> review workflow
          -> report workflow
          -> asset workflow
      -> engine/adapters
          -> data_value_common
          -> LLM adapter
          -> DB repositories
```

边界：

- frontend 只负责输入、展示、审核动作提交和交互状态。
- backend 负责项目状态、闸门、权限、Review、规则运行、LLM 编排、报告准入和资产回写。
- data_value_common 只提供可复用字段、规则、Prompt、场景插件和工具函数。

## 4. 前端实现设计

### 4.1 目录结构

建议从当前 `WorkbenchPage.vue` 单文件拆成：

```text
frontend/src/
  layouts/
    WorkbenchLayout.vue
  pages/
    LoginPage.vue
    ProjectListPage.vue
    ProjectCreatePage.vue
    workbench/
      ProjectOverviewPage.vue
      BusinessBriefPage.vue
      FieldImportPage.vue
      FieldReviewPage.vue
      BusinessObjectsPage.vue
      OpportunityListPage.vue
      OpportunityDetailPage.vue
      DataGapsPage.vue
      ValuationPage.vue
      SimulationPage.vue
      ReportPage.vue
      AssetWritebackPage.vue
      SettingsPage.vue
  components/
    workbench/
      AppSidebar.vue
      ContextBar.vue
      StatusBanner.vue
      GatePanel.vue
      ReviewHistory.vue
      ImpactPreview.vue
      FieldTable.vue
      FieldImportPanel.vue
      BusinessObjectTable.vue
      OpportunityCard.vue
      OpportunityScorePanel.vue
      DataGapTable.vue
      ValueRangePanel.vue
      SimulationResultPanel.vue
      ReportPreview.vue
      AssetCandidateTable.vue
  data/
    demoProject.ts
  services/
    api.ts
  types/
    project.ts
    brief.ts
    field.ts
    opportunity.ts
    review.ts
    report.ts
    asset.ts
```

拆分原则：

- 页面组件对应 P03-P15，每页只组织数据、状态和组件。
- 复用组件只接收 props 和 emit 事件，不直接请求 API。
- `services/api.ts` 封装所有 HTTP 请求。
- `types/` 放前后端契约，避免在页面内写临时类型。

### 4.2 路由设计

保留当前路径形态：

```text
/projects
/projects/new
/projects/:id/overview
/projects/:id/brief
/projects/:id/import
/projects/:id/field-review
/projects/:id/objects
/projects/:id/opportunities
/projects/:id/opportunity-detail/:opportunityId?
/projects/:id/data-gaps
/projects/:id/valuation
/projects/:id/simulation
/projects/:id/report
/projects/:id/assets
/projects/:id/settings
```

其中：

- P01：`/projects`
- P02：`/projects/new`
- P03-P15：项目内工作台页面

### 4.3 页面映射

| 原型 | 页面组件 | 当前状态 | 实现目标 |
|---|---|---|---|
| P01 项目列表页 | `ProjectListPage.vue` | 已有真实 jobs + 演示项目 | 扩展为 Project 列表，保留 jobs 兼容 |
| P02 创建项目页 | `ProjectCreatePage.vue` | 已有创建 jobs | 补业务简报、交付模式、隔离配置 |
| P03 项目详情首页 | `ProjectOverviewPage.vue` | 在 WorkbenchPage 内 | 展示项目摘要、闸门、状态快照 |
| P04 业务简报页 | `BusinessBriefPage.vue` | 演示表格 | 表单化保存目标、流程、频次、代价 |
| P05 字段导入页 | `FieldImportPage.vue` | 展示 raw_input | 支持粘贴/文件导入状态、列映射、错误清单 |
| P06 字段审核页 | `FieldReviewPage.vue` | 字段表 + 推理 | 支持筛选、批量确认、低置信队列、依据 |
| P07 业务对象映射页 | `BusinessObjectsPage.vue` | 演示对象表 | 展示对象、字段映射、关系和冲突 |
| P08 机会卡片列表页 | `OpportunityListPage.vue` | 演示卡片 | 生成控制、筛选、批量审核、GATE-02 状态 |
| P09 机会卡片详情页 | `OpportunityDetailPage.vue` | 第一张卡详情 | 详情、评分、字段/对象引用、审核记录 |
| P10 数据缺口页 | `DataGapsPage.vue` | 演示缺口表 | 必需/可选/增强字段、获取建议、影响卡片 |
| P11 价值估算页 | `ValuationPage.vue` | 演示变量表 | 区间变量、来源、假设审核、GATE-03 |
| P12 情景模拟页 | `SimulationPage.vue` | 演示对比表 | 规则型模拟参数、结果对比、解释确认 |
| P13 报告生成页 | `ReportPage.vue` | 演示报告预览 | 准入检查、产物清单、客户版过滤 |
| P14 资产回写页 | `AssetWritebackPage.vue` | 演示资产表 | 候选资产、回写决策、版本状态 |
| P15 系统设置页 | `SettingsPage.vue` | 演示状态表 | 规则、LLM Adapter、模板、审计只读/维护 |

### 4.4 视觉和交互要求

基于原型审查和当前 CSS，继续采用 B 端工作台风格：

- 深色或稳重侧边导航 + 浅色内容区。
- 主操作色使用蓝/青绿，警告使用琥珀，错误使用红。
- 卡片只用于单个信息块或候选对象，不做营销式大卡片。
- 表格密度适中，长表格需要横向滚动、分页或筛选。
- 移动端可以折叠为单列，但首要目标是桌面工作台。
- 不使用大屏、装饰性渐变和营销页结构。

## 5. 前端数据模型

### 5.1 Project

```ts
export interface Project {
  id: string
  name: string
  client_name: string
  industry: string
  delivery_mode: 'standard' | 's1_gap' | 'demo'
  stage: ProjectStage
  owner: string
  created_at: string
  updated_at: string
}
```

### 5.2 BusinessBrief

```ts
export interface BusinessBrief {
  project_id: string
  goal: string
  target_kpi: string
  current_decision_process: string
  decision_frequency: string
  cost_of_error: string
  current_data_sources: DataSource[]
  contacts: Contact[]
  review_status: ReviewStatus
}
```

### 5.3 GateStatus

```ts
export interface GateStatus {
  id: 'GATE-01' | 'GATE-02' | 'GATE-03' | 'GATE-04'
  title: string
  status: 'locked' | 'ready' | 'passed' | 'blocked' | 'needs_revalidation'
  blocking_reasons: string[]
  required_actions: string[]
  updated_at?: string
}
```

### 5.4 Review

```ts
export interface Review {
  id: string
  project_id: string
  object_type: string
  object_id: string
  object_version?: string
  action: 'confirm' | 'reject' | 'edit_confirm' | 'request_more_info' | 'rollback'
  reason: string
  reviewer: string
  reviewer_role: string
  created_at: string
}
```

### 5.5 OpportunityCard

```ts
export interface OpportunityCard {
  id: string
  project_id: string
  title: string
  business_issue: string
  current_decision: string
  business_action: string
  target_kpi: string
  value_types: string[]
  referenced_fields: string[]
  referenced_objects: string[]
  data_gaps: DataGap[]
  causal_hypotheses: CausalHypothesis[]
  scores: OpportunityScores
  review_status: ReviewStatus
  generated_by: 'rule_engine' | 'llm' | 'human' | 'system'
  confidence: number
}
```

### 5.6 ReportArtifact

```ts
export interface ReportArtifact {
  id: string
  project_id: string
  artifact_type: 'word' | 'excel' | 'one_page_summary'
  version: string
  status: 'draft' | 'ready' | 'confirmed' | 'client_ready' | 'superseded'
  includes_only_confirmed_content: boolean
  download_url?: string
}
```

## 6. 后端实现设计

### 6.1 API 路由规划

现有 `jobs` API 保留，用于兼容推理任务。新增领域 API：

```text
GET    /api/v1/projects
POST   /api/v1/projects
GET    /api/v1/projects/{project_id}
PATCH  /api/v1/projects/{project_id}

GET    /api/v1/projects/{project_id}/brief
PUT    /api/v1/projects/{project_id}/brief
POST   /api/v1/projects/{project_id}/brief/reviews

GET    /api/v1/projects/{project_id}/gates
POST   /api/v1/projects/{project_id}/gates/{gate_id}/evaluate

POST   /api/v1/projects/{project_id}/field-imports
GET    /api/v1/projects/{project_id}/fields
PATCH  /api/v1/projects/{project_id}/fields/{field_id}
POST   /api/v1/projects/{project_id}/fields/batch-review

GET    /api/v1/projects/{project_id}/objects
POST   /api/v1/projects/{project_id}/objects/generate

GET    /api/v1/projects/{project_id}/opportunities
POST   /api/v1/projects/{project_id}/opportunities/generate
GET    /api/v1/projects/{project_id}/opportunities/{opportunity_id}
PATCH  /api/v1/projects/{project_id}/opportunities/{opportunity_id}
POST   /api/v1/projects/{project_id}/opportunities/{opportunity_id}/reviews

GET    /api/v1/projects/{project_id}/data-gaps
GET    /api/v1/projects/{project_id}/value-estimates
POST   /api/v1/projects/{project_id}/simulations

GET    /api/v1/projects/{project_id}/reports
POST   /api/v1/projects/{project_id}/reports/generate
POST   /api/v1/projects/{project_id}/reports/{report_id}/confirm

GET    /api/v1/projects/{project_id}/assets
POST   /api/v1/projects/{project_id}/assets/writeback
```

### 6.2 后端模块规划

```text
backend/app/
  api/v1/
    routes_projects.py
    routes_briefs.py
    routes_gates.py
    routes_opportunities.py
    routes_reports.py
    routes_assets.py
  schemas/
    project.py
    brief.py
    gate.py
    opportunity.py
    report.py
    asset.py
  models/
    project.py
    brief.py
    review.py
    opportunity.py
    asset.py
    report.py
  repositories/
    projects.py
    reviews.py
    opportunities.py
    reports.py
    assets.py
  services/
    project_service.py
    gate_service.py
    review_service.py
    opportunity_service.py
    report_service.py
    asset_service.py
```

### 6.3 common 接入方式

已有接入点：

- `backend/app/services/field_parser.py`
- `backend/app/services/rule_engine.py`
- `backend/app/services/scenario_loader.py`

后续策略：

1. 字段解析和标签初筛继续调用 `data_value_common.components.fields` 与 `data_value_common.components.rules`。
2. 场景插件由 `ScenarioRegistry` 加载，API 返回 `plugin_trace` 供前端展示。
3. backend 负责合并多个 scenario 的规则、Prompt 片段和输出增强。
4. common 不写数据库、不定义 HTTP API、不处理项目状态机。

## 7. 分阶段实施计划

### 阶段 0：基线整理

目标：保证当前仓库状态可理解、可运行、可逐步演进。

任务：

- 记录当前未提交改动，区分既有改动和本轮改动。
- 运行 `python -m pytest` 获取后端基线。
- 运行前端构建或类型检查，确认 Vue 工程状态。
- 确认 `.env`、`dev.db`、`node_modules`、`dist` 等不进入提交。

产出：

- 基线验证记录。
- 当前架构问题清单。

### 阶段 1：前端页面拆分

目标：把 P03-P15 从 `WorkbenchPage.vue` 拆成独立页面，不改变功能。

任务：

- 新增 `WorkbenchLayout.vue`。
- 新增 `pages/workbench/*.vue`。
- 将现有 `Card`、`table`、`pillList` 等内联 render helper 替换为模板组件。
- 路由映射到独立页面。
- 保留 `demoProject.ts` 作为半真实数据源。

验收：

- P01-P15 均可访问。
- 演示项目完整点击链路不回退。
- 真实 jobs 项目仍可进入 P05/P06 并运行推理。
- 商务只读和 LLM 降级状态仍可展示。

### 阶段 2：统一前端类型与 API 客户端

目标：形成可对接后端的稳定前端数据契约。

任务：

- 拆分 `types.ts` 为领域类型。
- 扩展 `services/api.ts`，新增 project、brief、gate、opportunity、report、asset 方法。
- 将 demo 数据转换为符合正式类型的 mock adapter。
- 所有页面只消费 typed props，不直接拼临时对象。

验收：

- TypeScript 无明显类型错误。
- 所有页面可在 mock 和真实 job 两种模式下运行。
- 页面代码不再出现大量临时字符串状态。

### 阶段 3：项目与业务简报后端化

目标：P01-P04 从 jobs 兼容模式过渡到 Project 模型。

任务：

- 新增 `Project`、`BusinessBrief`、`DataSource`、`Review` 最小模型。
- 新增 projects 和 brief API。
- P01 展示真实 Project 列表，兼容旧 jobs。
- P02 创建 Project，并可选创建初始 job。
- P04 支持保存业务简报、确认/驳回简报。

验收：

- 能创建一个标准诊断项目。
- 能保存业务目标、KPI、判断流程、频次、代价。
- BusinessBrief 确认动作写入 Review。

### 阶段 4：字段导入与字段审核后端化

目标：P05-P06 成为真实导入和审核入口。

任务：

- 复用现有 jobs/raw_fields 逻辑，补 Project 关联。
- 字段导入支持粘贴输入，文件导入可先保留占位。
- 字段解析调用 common field parser。
- 字段标签建议调用 common rules + LLM workflow。
- 字段审核动作写入 Review。
- GateService 计算 GATE-01 状态。

验收：

- 支持 3-100 字段的基本导入。
- 支持低置信字段标记。
- 支持批量确认和驳回。
- GATE-01 不允许绕过未确认字段/对象条件。

### 阶段 5：业务对象与机会卡片

目标：P07-P09 支撑核心交付对象 OpportunityCard。

任务：

- 新增 `BusinessObject` 和 `OpportunityCard` 模型。
- 对象映射由规则生成候选，人工确认。
- 机会卡片生成引用已确认字段和业务简报。
- LLM 输出必须经过 schema 校验。
- P08 支持生成控制、筛选、批量审核。
- P09 支持详情、评分、引用字段、数据缺口方向和 Review。
- GateService 计算 GATE-02。

验收：

- 每张机会卡片引用真实字段。
- 不允许生成泛泛的“可用于分析”。
- 只有 confirmed 卡片进入后续报告候选。
- 商务人员只看 confirmed 且允许对外内容。

### 阶段 6：数据缺口、价值估算和模拟

目标：P10-P12 跑通从机会卡片到验证假设的链路。

任务：

- 新增 `FieldRequirement`、`DataGap`、`CausalHypothesis`、`ValueEstimate`、`SimulationRun`。
- 数据缺口区分必需、可选、增强字段。
- 价值估算采用区间变量，不输出收益承诺。
- 情景模拟只做规则型模拟，不做统计因果结论。
- GateService 计算 GATE-03。

验收：

- 每个缺口能说明影响卡片和获取建议。
- 价值区间变量有来源。
- 模拟结果能显示基线、情景、差异和解释。
- 页面明确模拟结果只用于验证假设。

### 阶段 7：报告与资产回写

目标：P13-P14 形成交付闭环。

任务：

- 新增 `Report`、`ReportArtifact`、`AssetCandidate`、`AssetVersion`。
- 报告生成前执行准入检查。
- 客户版报告过滤未确认内容。
- 资产回写生成增量清单。
- 产品/知识工程师确认回写范围，技术负责人执行版本化发布。
- GateService 计算 GATE-04。

验收：

- 客户版报告只包含 confirmed 内容。
- 未通过准入检查时禁止导出客户版。
- 资产回写必须有人工确认。
- 项目关闭前必须完成资产处置。

### 阶段 8：系统设置与运维视图

目标：P15 支撑规则、LLM、模板和审计的内部维护。

任务：

- 展示 enabled scenarios、common version、LLM mode、Prompt version。
- 展示规则引擎健康状态。
- 展示配置变更审计。
- 首版可只读，维护动作后续补。

验收：

- 能看出当前是否 LLM 降级。
- 能看出启用的 scenario 插件。
- 能看出 common 版本和规则/Prompt 版本。

## 8. 测试与验证

### 8.1 后端测试

最小命令：

```bash
python -m pytest
```

重点补测试：

- field parser 分隔、去重、边界。
- scenario_loader 启用/禁用场景。
- OpportunityCard schema 校验。
- Review 只追加不可修改。
- GateService 四个闸门判断。
- 商务只读过滤。
- 报告准入过滤未确认内容。

### 8.2 前端验证

建议命令：

```bash
cd frontend
npm run build
```

如果项目已有 lint/typecheck，再补：

```bash
npm run typecheck
```

页面走查：

- 演示项目 P01-P15 全链路。
- 真实 job 创建后进入 P05/P06 推理。
- LLM 降级状态切换。
- 商务角色只读。
- 前置锁定、空状态、失败状态。
- 移动端和桌面端基本布局。

### 8.3 端到端验收场景

第一批 E2E 以原型审查的 11 步为准：

1. 创建标准诊断项目。
2. 确认业务简报。
3. 导入并审核字段和业务对象，通过 GATE-01。
4. 生成、审核并确认 3-5 张机会卡片，通过 GATE-02。
5. 审核数据缺口、价值区间和因果假设，通过 GATE-03。
6. 执行一条规则型情景模拟。
7. 完成报告准入、人工确认和客户版导出，通过 GATE-04。
8. 完成资产处置、批准发布和项目关闭。
9. 检查 LLM 降级流程。
10. 检查修改已确认内容后的下游重审流程。
11. 检查商务人员只读和客户版下载流程。

## 9. 关键风险

| 风险 | 影响 | 处理 |
|---|---|---|
| 继续堆叠 `WorkbenchPage.vue` | 页面复杂度失控 | 先拆页面和组件，再补功能 |
| 前端硬编码闸门规则 | 后端状态不一致 | Gate 状态必须由 backend 返回 |
| mock 数据伪造成真实结论 | 误导验收 | mock 必须标注演示态，真实结论来自 Review |
| 机会卡片质量弱 | 产品核心价值不足 | 强制引用字段、KPI、动作、缺口和验证计划 |
| 报告混入候选内容 | 对外交付风险 | 客户版报告只读 confirmed + client_ready |
| common 边界被破坏 | 复用性下降 | common 不写库、不暴露 HTTP、不处理状态机 |
| LLM 失败阻断主流程 | 交付不可用 | 规则 + 人工模式必须可继续 |

## 10. 推荐近期任务

### V1

- 拆分 `WorkbenchPage.vue` 为布局、页面和组件。
- 建立 `types/` 领域类型。
- 将 demo 数据适配到正式类型。
- 保证 P01-P15 全链路仍可浏览。

### V2

- 新增 Project、BusinessBrief、Review、GateStatus 后端最小模型。
- P01-P04 接真实 Project API。
- P05-P06 接字段导入、推理和审核。

### V3

- 新增 OpportunityCard 和 BusinessObject 后端模型。
- P07-P09 接真实对象和机会卡片。
- 补 GATE-01/GATE-02 真实计算。

### Later

- P10-P15 后端化。
- 报告文件生成和资产版本化。
- 规则/Prompt 配置维护界面。
- Playwright 端到端回归。

## 11. 完成定义

本计划对应的原型实现完成，至少应满足：

- P01-P15 均有真实 Vue 页面，不依赖静态 HTML。
- 主链路可通过真实或半真实数据完整走通。
- 后端返回项目状态、闸门状态、Review 历史和可执行动作。
- 机会卡片是核心对象，字段、对象、缺口、价值、报告围绕卡片组织。
- `data_value_common` 仅作为后端可复用组件库使用。
- `python -m pytest` 通过。
- 前端构建通过。
- 客户版报告不包含未确认内容。
- 商务角色无法看到内部候选、审核理由和 Prompt/规则细节。
