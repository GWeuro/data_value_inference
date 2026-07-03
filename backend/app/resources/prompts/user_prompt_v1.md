请基于以下输入生成数据价值分析结果。

【用户目标】
{{user_goals_json}}

【字段清单】
{{raw_fields_json}}

【规则初筛结果】
{{rule_candidates_json}}

【历史确认案例】
{{historical_confirmed_cases_json}}

【数据结构化特征 (LimiX Extract)】
{{limix_features_json}}

请完成以下任务：
1. 为每个字段生成标准化理解、价值标签、单字段潜在用途、置信度和推理依据，每项用短句。
2. 找出 1 到 2 个多字段组合涌现场景。
3. 每个组合场景需要包含字段组合、场景名称、业务目标、核心逻辑、可产出结果、数据缺口、置信度，以及为什么组合后才有价值，每项用短句。
4. 生成一段不超过 80 字的价值总结文案。
5. 生成 2 个项目切入点。

必须返回以下 JSON 结构：
{{output_schema_json}}
