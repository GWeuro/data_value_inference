import type { Field, Opportunity, FlowStep, JobDetail, SingleFieldValue } from '../types'

export const demoProject = {
  id: 'demo-project',
  name: '国网输电通道误报治理',
  client: '国家电网',
  industry: '电力运检',
  deliveryMode: 'standard',
  stage: 'cards_confirmed',
  owner: '高唯',
  llmStatus: 'enabled',
  role: '产品/知识工程师',
  goal: '降低输电通道监控隐患告警的误报率，拦截无效告警，减少一线核查工时浪费',
  kpi: '隐患告警误报拦截率',
  process: '人工核查人员每日对视频监控系统产生的告警逐一核查，结合气象、工作票等信息判断是否为误报',
  decisionFrequency: '实时',
  costOfError: '一线班组每天花费大量时间核查无效告警（误报），导致人力浪费，或因漏报导致输电线路安全事故'
}

export const dataSources = [
  { code: 'SRC-01', name: '输电通道视频监控系统', status: '已确认' },
  { code: 'SRC-02', name: '微气象监测系统', status: '已确认' },
  { code: 'SRC-03', name: '运检管理系统(工作票)', status: '已确认' },
  { code: 'SRC-04', name: '历史告警与复核系统', status: '已确认' },
  { code: 'SRC-05', name: '无人机巡检核查系统', status: '部分可用' }
]

export const demoFields: Field[] = [
  { name: 'tower_id', source: 'SRC-01', tag: 'IDENTITY', use: '识别隐患关联杆塔', status: '已确认' },
  { name: 'alarm_id', source: 'SRC-01', tag: 'IDENTITY', use: '标识原始告警事件', status: '已确认' },
  { name: 'alarm_time', source: 'SRC-01', tag: 'TIME', use: '告警触发时间戳', status: '已确认' },
  { name: 'alarm_type', source: 'SRC-01', tag: 'BEHAVIOR', use: '告警隐患类型描述', status: '已确认' },
  { name: 'humidity', source: 'SRC-02', tag: 'STATUS', use: '环境相对湿度数值', status: '已确认' },
  { name: 'wind_speed', source: 'SRC-02', tag: 'STATUS', use: '风速风向监测数值', status: '已确认' },
  { name: 'work_ticket_id', source: 'SRC-03', tag: 'DECISION', use: '当前杆塔区段的工作票ID', status: '已确认' },
  { name: 'work_status', source: 'SRC-03', tag: 'STATUS', use: '检修计划工作状态', status: '已确认' },
  { name: 'review_result', source: 'SRC-04', tag: 'PERFORMANCE', use: '人工复核误报/真实结论', status: '已确认' },
  { name: 'labor_hours', source: 'SRC-04', tag: 'VALUE', use: '人工现场核查消耗工时', status: '已确认' },
  { name: 'video_stream_status', source: 'SRC-01', tag: 'QUALITY', use: '视频流连通率及质量评分', status: '已确认' },
  { name: 'drone_verification_status', source: 'SRC-05', tag: 'STATUS', use: '无人机复检确认状态', status: '部分可用' },
  { name: 'camera_id', source: 'SRC-01', tag: 'IDENTITY', use: '监控摄像机ID属性', status: '已确认' },
  { name: 'fire_danger_index', source: '未提供', tag: 'RISK', use: '森林防火火险指数', status: '缺失' },
  { name: 'line_name', source: 'SRC-01', tag: 'RELATION', use: '关联输电线路名称', status: '已确认' }
]

export const businessObjects = [
  { object: '空间与资产层', fields: 'tower_id、camera_id、line_name', status: '已确认' },
  { object: '风险事件层', fields: 'alarm_id、alarm_time、alarm_type', status: '已确认' },
  { object: '证据与上下文层', fields: 'humidity、wind_speed、work_ticket_id、work_status', status: '已确认' },
  { object: '业务操作与闭环层', fields: 'review_result、labor_hours、video_stream_status', status: '已确认' }
]

export const demoOpportunities: Opportunity[] = [
  {
    title: '基于微气象与历史样本核验云雾误报山火',
    issue: '视频监控AI识别算法受能见度、水汽影响，常将云雾误判为山火烟雾，导致大量无效核查。',
    action: '结合湿度、风速及该点位历史误报率，对低火险天气下的山火告警进行置信度纠偏。',
    kpi: '山火烟雾告警误报率 (降低 75%)',
    valueType: '提效、避险',
    status: 'confirmed',
    fields: ['alarm_type', 'humidity', 'wind_speed', 'review_result'],
    dataGaps: ['fire_danger_index']
  },
  {
    title: '基于运检工作票核验计划作业误报外破',
    issue: '吊车等施工机械进入通道进行正常的计划内检修时，被监控算法误报为外力破坏隐患。',
    action: '自动比对同一杆塔、时段的检修工作票，对匹配的工作计划告警进行白名单自动过滤。',
    kpi: '外破告警自动过滤率 (过滤 90%)',
    valueType: '提效',
    status: 'confirmed',
    fields: ['alarm_type', 'work_ticket_id', 'work_status', 'tower_id'],
    dataGaps: ['drone_verification_status']
  },
  {
    title: '基于空间校验与无人机补证核验局部机械漏识别',
    issue: '吊车臂架局部被遮挡时，AI算法置信度过低，容易漏报引起外破事故。',
    action: '对处于施工高发区、周边有许可施工项目的低置信度告警，触发无人机抵近补证拍摄核验。',
    kpi: '高风险隐患漏报率 (降低 95%)',
    valueType: '避险',
    status: 'confirmed',
    fields: ['alarm_type', 'video_stream_status', 'drone_verification_status', 'camera_id'],
    dataGaps: ['fire_danger_index']
  }
]

export const dataGaps = [
  { need: '告警时间与类型', importance: '必需', status: 'available', suggestion: '使用监控系统事件记录' },
  { need: '微气象环境湿度', importance: '必需', status: 'available', suggestion: '从微气象监测系统直接接入' },
  { need: '检修工作票数据', importance: '必需', status: 'available', suggestion: '从运检系统定时同步' },
  { need: '森林防火火险指数', importance: '可选', status: 'missing', suggestion: '需向气象局采购外部气象数据源' },
  { need: '无人机复检确认状态', importance: '增强', status: 'partial', suggestion: '需要配置无人机巡检系统接口' }
]

export const valueVariables = [
  { variable: 'A 单次业务动作价值', lower: '300', upper: '800', unit: 'CNY/次', source: '人工现场核查平均成本(含车辆、人工、时效)' },
  { variable: 'DELTA_P 判断改善区间', lower: '0.65', upper: '0.78', unit: '比例', source: '历史误报率和过滤置信度' },
  { variable: 'F 年发生频次', lower: '12,000', upper: '18,000', unit: '次/年', source: '月度告警统计数据' },
  { variable: 'E 可审计系数', lower: '0.80', upper: '0.90', unit: '比例', source: '现场闭环核查记录可信度' }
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
  { object: '机会卡片', name: '基于微气象与历史样本核验云雾误报山火', action: '确认', reviewer: '高唯', time: '演示态', reason: '字段引用完整，进入数据缺口与价值估算' },
  { object: '字段标签', name: 'humidity', action: '确认', reviewer: '高唯', time: '演示态', reason: '可作为微气象背景环境校验字段' }
]

export function fieldsFromJob(job?: JobDetail | null): Field[] {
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

export function opportunitiesFromJob(job?: JobDetail | null): Opportunity[] {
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
