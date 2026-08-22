# 因果 DAG 人工评审记录

本模板是 `causal_evidence` 进入确认流程前的必填审计材料。LLM 只能提供草稿，不能代替签字。

## 问题与时间顺序

- `project_id`：
- `study_id`：
- 分析单位：
- treatment 与赋值时点：
- outcome 与观察窗口：
- estimand（ATE/ATT/CATE）：
- `dag_revision` / 图文件 SHA-256：
- 时间顺序已核对：是 / 否

## 识别审查

- 调整集及每个变量为何位于 treatment 之前：
- 可能的未观测混杂：
- SUTVA、一致性、可交换性、正值性是否可辩护：
- 是否存在 collider、mediator 或 post-treatment variable 被错误调整：
- 干预是否可执行，估计单位是否有业务含义：

## 数据与诊断

- 数据快照 SHA-256、样本量、缺失及选择机制：
- treatment/control 数量和 propensity 重叠：
- placebo、subset、random common cause 结果：
- 未观测混杂敏感性与 EconML 交叉估计：
- 仍未检验的假设和禁止外推范围：

## 决议

- 结论：confirmed / rejected / needs_more_info
- reviewer / role / timestamp：
- 评审意见：
- 对应 GATE-03 状态：

只有 `confirmed`、DAG revision 匹配且 GATE-03 passed 时，才调用内部 causal confirmation API；确认后生成新的不可变证据，不覆盖技术评测原件。
