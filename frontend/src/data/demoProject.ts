import type { DemoField, DemoOpportunity, FlowStep, JobDetail, SingleFieldValue } from '../types'

export const demoProject = {
  id: 'demo-project',
  name: '核心业务运营效率诊断',
  client: 'CLIENT-A',
  industry: '通用业务运营',
  deliveryMode: 'standard',
  stage: 'cards_confirmed',
  owner: '产品/知识工程师 A',
  llmStatus: 'enabled',
  role: '产品/知识工程师',
  goal: '缩短高优先级业务事件的闭环时长',
  kpi: '高优先级事件平均闭环时长',
  process: '运营负责人每天根据事件等级、历史处理结果和当前资源状态调整处理优先级',
  decisionFrequency: '每日',
  costOfError: '关键事件处理延迟、重复处理和资源占用增加'
}

export const dataSources = [
  { code: 'SRC-01', name: '核心业务系统', status: '已确认' },
  { code: 'SRC-02', name: '事件记录系统', status: '已确认' },
  { code: 'SRC-03', name: '处理工单系统', status: '已确认' },
  { code: 'SRC-04', name: '结果评价系统', status: '已确认' },
  { code: 'SRC-05', name: '资源状态数据', status: '部分可用' }
]

export const demoFields: DemoField[] = [
  { name: 'subject_id', source: 'SRC-01', tag: 'IDENTITY', use: '识别业务主体', status: '已确认' },
  { name: 'event_id', source: 'SRC-02', tag: 'IDENTITY', use: '识别业务事件', status: '已确认' },
  { name: 'event_time', source: 'SRC-02', tag: 'TIME', use: '事件发生时间', status: '已确认' },
  { name: 'event_type', source: 'SRC-02', tag: 'BEHAVIOR', use: '事件类型', status: '已确认' },
  { name: 'priority_level', source: 'SRC-02', tag: 'RISK', use: '当前优先级', status: '候选' },
  { name: 'status_code', source: 'SRC-01', tag: 'STATUS', use: '当前状态', status: '已确认' },
  { name: 'action_type', source: 'SRC-03', tag: 'BEHAVIOR', use: '处理动作', status: '已确认' },
  { name: 'action_result', source: 'SRC-03', tag: 'PERFORMANCE', use: '处理结果', status: '已确认' },
  { name: 'processing_duration', source: 'SRC-03', tag: 'PERFORMANCE', use: '闭环时长', status: '已确认' },
  { name: 'cost_amount', source: 'SRC-03', tag: 'VALUE', use: '处理成本', status: '已确认' },
  { name: 'feedback_score', source: 'SRC-04', tag: 'QUALITY', use: '结果评价', status: '已确认' },
  { name: 'resource_availability', source: 'SRC-05', tag: 'STATUS', use: '当前可用资源', status: '部分可用' },
  { name: 'root_cause_code', source: '未提供', tag: 'DECISION', use: '事件根因', status: '缺失' }
]

export const businessObjects = [
  { object: '业务主体', fields: 'subject_id', status: '已确认' },
  { object: '业务事件', fields: 'event_id、event_time、event_type、priority_level', status: '已确认' },
  { object: '处理动作', fields: 'action_type、action_result、processing_duration', status: '已确认' },
  { object: '资源状态', fields: 'resource_availability', status: '候选，需补充' },
  { object: '结果评价', fields: 'feedback_score、cost_amount', status: '已确认' }
]

export const demoOpportunities: DemoOpportunity[] = [
  {
    title: '优化高优先级业务事件处理顺序',
    issue: '当前优先级主要依赖事件等级，缺少历史处理效果和资源状态的联合判断',
    action: '按风险、历史处理结果和资源可用性调整处理顺序',
    kpi: '高优先级事件平均闭环时长',
    valueType: '提效、避险',
    status: '已确认',
    fields: ['event_type', 'priority_level', 'action_result', 'processing_duration'],
    dataGaps: ['resource_availability', 'root_cause_code']
  },
  {
    title: '降低重复处理事件比例',
    issue: '相似事件的历史处理结果没有被稳定用于新事件判断',
    action: '为相似事件推荐已验证处理路径',
    kpi: '重复处理事件比例',
    valueType: '提效',
    status: '候选',
    fields: ['event_type', 'action_result', 'feedback_score'],
    dataGaps: ['root_cause_code']
  },
  {
    title: '提前识别高风险业务事件',
    issue: '风险等级与处理资源没有形成统一排序依据',
    action: '提前标记可能延迟闭环的事件',
    kpi: '高风险事件延迟率',
    valueType: '避险',
    status: '候选',
    fields: ['priority_level', 'status_code', 'resource_availability'],
    dataGaps: ['root_cause_code']
  },
  {
    title: '优化资源分配与处理节奏',
    issue: '资源可用性只被人工临时参考，缺少结构化留痕',
    action: '按资源状态调整处理批次和责任分配',
    kpi: '资源占用时长',
    valueType: '提效、降本',
    status: '候选',
    fields: ['resource_availability', 'processing_duration', 'cost_amount'],
    dataGaps: []
  }
]

export const dataGaps = [
  { need: '事件类型与时间', importance: '必需', status: 'available', suggestion: '使用现有事件记录' },
  { need: '历史处理结果', importance: '必需', status: 'available', suggestion: '使用现有工单结果' },
  { need: '当前资源可用性', importance: '必需', status: 'partial', suggestion: '补齐更新频率和负责人' },
  { need: '事件根因编码', importance: '可选', status: 'missing', suggestion: '在事件复盘中增加结构化记录' },
  { need: '结果评价', importance: '增强', status: 'available', suggestion: '使用现有反馈数据' }
]

export const valueVariables = [
  { variable: 'A 单次业务动作价值', lower: '2,000', upper: '5,000', unit: 'CNY/次', source: '业务负责人估算，待客户确认' },
  { variable: 'DELTA_P 判断改善区间', lower: '0.08', upper: '0.15', unit: '比例', source: '候选假设' },
  { variable: 'F 年发生频次', lower: '100', upper: '180', unit: '次/年', source: '业务简报' },
  { variable: 'E 可审计系数', lower: '0.50', upper: '0.70', unit: '比例', source: '当前证据完整度' }
]

export const flowSteps: Omit<FlowStep, 'path'>[] = [
  { id: 'overview', page: 'P03', title: '项目详情首页', status: 'completed' },
  { id: 'brief', page: 'P04', title: '业务简报', status: 'completed' },
  { id: 'import', page: 'P05', title: '字段导入', status: 'completed' },
  { id: 'field-review', page: 'P06', title: '字段审核', status: 'completed' },
  { id: 'objects', page: 'P07', title: '业务对象映射', status: 'completed' },
  { id: 'opportunities', page: 'P08', title: '机会卡片列表', status: 'completed' },
  { id: 'opportunity-detail', page: 'P09', title: '机会卡片详情', status: 'current' },
  { id: 'data-gaps', page: 'P10', title: '数据缺口', status: 'available' },
  { id: 'valuation', page: 'P11', title: '价值估算', status: 'available' },
  { id: 'simulation', page: 'P12', title: '情景模拟', status: 'available' },
  { id: 'report', page: 'P13', title: '报告生成', status: 'available' },
  { id: 'assets', page: 'P14', title: '资产回写', status: 'locked' },
  { id: 'settings', page: 'P15', title: '系统设置', status: 'available' }
]

export const reviewRows = [
  { object: '机会卡片', name: '优化高优先级业务事件处理顺序', action: '确认', reviewer: '产品/知识工程师 A', time: '演示态', reason: '字段引用完整，进入数据缺口与价值估算' },
  { object: '字段标签', name: 'processing_duration', action: '确认', reviewer: '产品/知识工程师 A', time: '演示态', reason: '可作为闭环时长度量字段' }
]

export function fieldsFromJob(job?: JobDetail | null): DemoField[] {
  if (!job) return demoFields
  if (job.single_field_values?.length) {
    return job.single_field_values.map((field) => ({
      name: field.raw_field,
      source: '真实推理结果',
      tag: field.value_tags[0] || '待确认',
      use: field.potential_use,
      status: '候选'
    }))
  }
  const rawFields = job.raw_input.split(/[\n,;；，、]/).map((item) => item.trim()).filter(Boolean)
  if (!rawFields.length) return demoFields
  return rawFields.map((name) => ({ name, source: '真实任务输入', tag: '待推理', use: '等待字段审核', status: '候选' }))
}

export function opportunitiesFromJob(job?: JobDetail | null): DemoOpportunity[] {
  if (!job?.emergent_scenarios?.length) return demoOpportunities
  return job.emergent_scenarios.map((scenario) => ({
    title: scenario.scenario_name,
    issue: scenario.logic,
    action: scenario.why_combination_matters,
    kpi: scenario.business_goals.join('、') || demoProject.kpi,
    valueType: '待人工确认',
    status: '候选',
    fields: scenario.fields,
    dataGaps: scenario.data_gaps
  }))
}

export function singleFieldRows(job?: JobDetail | null): SingleFieldValue[] {
  return job?.single_field_values?.length ? job.single_field_values : demoFields.map((field) => ({
    raw_field: field.name,
    normalized_meaning: field.use,
    value_tags: [field.tag],
    potential_use: field.use,
    confidence: field.status === '已确认' ? 0.86 : 0.62,
    reasoning: '演示数据协议中的字段用途，需在真实项目中人工审核。'
  }))
}
