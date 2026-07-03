<template>
  <main class="workbench-shell">
    <aside class="sidebar">
      <RouterLink class="brand" to="/projects">
        <span class="brand-mark">DV</span>
        <span>诊断工作台</span>
      </RouterLink>
      <nav class="flow-nav">
        <RouterLink
          v-for="step in flow"
          :key="step.id"
          :to="step.path"
          class="flow-link"
          :class="{ active: step.id === pageId, locked: step.status === 'locked' }"
        >
          <span>{{ step.page }}</span>
          <strong>{{ step.title }}</strong>
          <small>{{ step.status }}</small>
        </RouterLink>
      </nav>
    </aside>

    <section class="workspace">
      <header class="context-bar">
        <div>
          <p class="eyebrow">{{ pageTitle }}</p>
          <h1>{{ context.name }}</h1>
          <p>{{ context.client }} · {{ context.industry }} · {{ context.deliveryMode }} · {{ context.stage }}</p>
        </div>
        <div class="context-actions">
          <select v-model="role" aria-label="当前角色">
            <option>产品/知识工程师</option>
            <option>技术负责人</option>
            <option>商务人员</option>
            <option>系统管理员</option>
          </select>
          <span class="status-pill" :class="{ warning: llmMode === 'degraded' }">LLM {{ llmMode }}</span>
          <button class="ghost-action" @click="loadJob">刷新</button>
        </div>
      </header>

      <section v-if="isBusinessRole" class="status-banner warning">
        <strong>商务只读视图</strong>
        <span>仅显示已确认、允许对外的摘要；候选内容、内部审核理由和未确认结论已隐藏。</span>
      </section>
      <section v-else-if="llmMode === 'degraded'" class="status-banner warning">
        <strong>规则 + 人工模式</strong>
        <span>LLM 降级不改变页面结构、闸门和人工审核流程。</span>
      </section>
      <section v-else class="status-banner">
        <strong>半真实接口</strong>
        <span>{{ isRealProject ? '当前项目已接入真实 jobs 数据。' : '当前为演示项目，业务闭环由统一演示数据协议驱动。' }}</span>
      </section>

      <section v-if="error" class="error-box">
        <strong>状态聚合失败</strong>
        <span>{{ error }}</span>
        <button class="ghost-action" @click="loadJob">重新请求</button>
      </section>

      <component
        :is="currentComponent"
        :job="job"
        :fields="fields"
        :opportunities="opportunities"
        :business-role="isBusinessRole"
        :loading="loading"
        :running-inference="runningInference"
        @run-inference="runInference"
      />
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, onMounted, ref, watch, type PropType } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../services/api'
import type { DemoField, DemoOpportunity, FlowStep, JobDetail } from '../types'
import {
  businessObjects,
  dataGaps,
  dataSources,
  demoFields,
  demoOpportunities,
  demoProject,
  fieldsFromJob,
  flowSteps,
  opportunitiesFromJob,
  reviewRows,
  singleFieldRows,
  valueVariables
} from '../data/demoProject'

type PageProps = {
  job: JobDetail | null
  fields: DemoField[]
  opportunities: DemoOpportunity[]
  businessRole: boolean
  loading: boolean
  runningInference: boolean
}

const runtimePageProps = {
  job: { type: Object as PropType<JobDetail | null>, default: null },
  fields: { type: Array as PropType<DemoField[]>, required: true },
  opportunities: { type: Array as PropType<DemoOpportunity[]>, required: true },
  businessRole: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  runningInference: { type: Boolean, default: false }
}

function makePage(render: (props: PageProps) => ReturnType<typeof h>) {
  return defineComponent({
    props: runtimePageProps,
    setup(props) {
      return () => render(props as PageProps)
    }
  })
}

const route = useRoute()
const job = ref<JobDetail | null>(null)
const loading = ref(false)
const runningInference = ref(false)
const error = ref('')
const role = ref(localStorage.getItem('workbench_role') || demoProject.role)
const llmMode = ref<'enabled' | 'degraded'>('enabled')

const projectId = computed(() => String(route.params.id || demoProject.id))
const pageId = computed(() => String(route.meta.pageId || 'overview'))
const pageTitle = computed(() => String(route.meta.title || '项目页面'))
const isRealProject = computed(() => projectId.value !== demoProject.id)
const isBusinessRole = computed(() => role.value === '商务人员')
const context = computed(() => ({
  ...demoProject,
  id: projectId.value,
  name: job.value?.name || demoProject.name,
  stage: job.value?.status === 'succeeded' ? 'cards_confirmed' : demoProject.stage
}))
const fields = computed(() => fieldsFromJob(job.value))
const opportunities = computed(() => opportunitiesFromJob(job.value))
const flow = computed<FlowStep[]>(() => flowSteps.map((step) => ({
  ...step,
  path: `/projects/${projectId.value}/${step.id}`,
  status: step.id === pageId.value ? 'current' : step.status
})))

watch(role, (value) => localStorage.setItem('workbench_role', value))
watch(() => route.fullPath, loadJob)

async function loadJob() {
  if (!isRealProject.value) {
    job.value = null
    error.value = ''
    return
  }
  loading.value = true
  error.value = ''
  try {
    job.value = await api.getJob(projectId.value)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '项目状态加载失败'
  } finally {
    loading.value = false
  }
}

async function runInference() {
  if (!isRealProject.value) {
    llmMode.value = llmMode.value === 'enabled' ? 'degraded' : 'enabled'
    return
  }
  runningInference.value = true
  error.value = ''
  try {
    await api.inferJob(projectId.value)
    await loadJob()
  } catch (err) {
    error.value = err instanceof Error ? err.message : '推理执行失败'
  } finally {
    runningInference.value = false
  }
}

function tagClass(status: string) {
  if (['已确认', 'available', 'succeeded'].includes(status)) return 'success'
  if (['部分可用', 'partial', '候选', 'pending'].includes(status)) return 'warning'
  if (['缺失', 'missing', 'failed'].includes(status)) return 'danger'
  return ''
}

const Card = defineComponent({
  props: { title: { type: String, required: true }, muted: { type: String, default: '' } },
  setup(props, { slots }) {
    return () => h('article', { class: 'panel' }, [
      h('div', { class: 'panel-head' }, [h('div', [h('h2', props.title), props.muted ? h('p', props.muted) : null])]),
      slots.default?.()
    ])
  }
})

const OverviewPage = makePage((props) => h('div', { class: 'page-grid' }, [
  h(Card, { title: '项目摘要', muted: 'P03 项目详情首页' }, () => [
    h('div', { class: 'metric-grid' }, [
      metric('当前阶段', context.value.stage),
      metric('确认字段', String(props.fields.filter((field) => field.status === '已确认').length)),
      metric('机会卡片', String(props.opportunities.length)),
      metric('当前角色', role.value)
    ])
  ]),
  h(Card, { title: '四个闸门', muted: '只读展示，不能在 P03 直接通过' }, () => h('div', { class: 'gate-grid' }, [
    gate('GATE-01', '业务简报完整', '通过', 'Review 可追溯'),
    gate('GATE-02', '确认 3-5 张卡片', '演示态', '数量口径待完整后端模型'),
    gate('GATE-03', '报告仅含确认内容', '可进入', 'P13 客户版过滤候选'),
    gate('GATE-04', '资产处置闭环', '锁定', '进入 P14 后处理')
  ])),
  h(Card, { title: '最近审核', muted: props.businessRole ? '商务视图隐藏内部理由' : 'Review 只追加不可修改' }, () => props.businessRole ? h('div', { class: 'empty-state' }, '商务角色不可查看内部审核理由。') : table(['对象类型', '对象名称', '动作', '审核人', '理由'], reviewRows.map((row) => [row.object, row.name, row.action, row.reviewer, row.reason]))),
  h(Card, { title: '推荐下一步', muted: '由 Domain Core 返回前先使用演示流程' }, () => [
    h('p', '继续进入机会卡片详情，确认已选机会的数据缺口、价值区间和报告输出。'),
    h('a', { class: 'secondary-action', href: `/projects/${projectId.value}/opportunity-detail` }, '进入 P09')
  ])
]))

const BriefPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '业务简报', muted: 'P04 使用演示数据，后续接 Project Brief API' }, () => table(['字段', '内容'], [
    ['业务目标', demoProject.goal],
    ['目标 KPI', demoProject.kpi],
    ['当前判断流程', demoProject.process],
    ['判断频次', demoProject.decisionFrequency],
    ['错误或低效代价', demoProject.costOfError]
  ])),
  h(Card, { title: '数据来源', muted: '来源状态必须可追溯' }, () => table(['来源代码', '来源名称', '状态'], dataSources.map((row) => [row.code, row.name, row.status])))
]))

const ImportPage = makePage((props) => h('div', { class: 'page-grid' }, [
  h(Card, { title: '字段导入', muted: 'P05 优先读取真实任务输入' }, () => [
    props.job ? h('pre', { class: 'code-block' }, props.job.raw_input) : h('div', { class: 'empty-state' }, '演示项目使用预置字段清单。'),
    h('div', { class: 'action-row' }, [
      h('button', { class: 'primary-action', disabled: props.runningInference, onClick: () => emitRunInference() }, props.runningInference ? '推理中...' : isRealProject.value ? '运行真实推理' : '切换 LLM 降级演示')
    ])
  ]),
  h(Card, { title: '字段预览', muted: '字段分隔支持换行、逗号、分号、顿号' }, () => fieldTable(props.fields))
]))

const FieldReviewPage = makePage((props) => h('div', { class: 'page-grid' }, [
  h(Card, { title: '字段审核', muted: 'P06 字段状态不能绕过人工审核' }, () => [
    props.loading ? h('div', { class: 'empty-state' }, '正在加载字段...') : fieldTable(props.fields),
    h('div', { class: 'action-row' }, [
      h('button', { class: 'primary-action', disabled: props.runningInference, onClick: () => emitRunInference() }, props.runningInference ? '推理中...' : '运行/刷新推理'),
      h('span', { class: 'muted' }, '确认动作首版为演示态，不写入 Review。')
    ])
  ]),
  h(Card, { title: '单字段价值图谱', muted: '真实推理结果优先，否则显示演示数据' }, () => table(['字段', '标准化含义', '标签', '置信度', '依据'], singleFieldRows(props.job).map((row) => [row.raw_field, row.normalized_meaning, row.value_tags.join('、'), `${Math.round(row.confidence * 100)}%`, row.reasoning])))
]))

const ObjectsPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '业务对象映射', muted: 'P07 字段到业务对象的中间层' }, () => table(['对象', '支撑字段', '状态'], businessObjects.map((row) => [row.object, row.fields, row.status]))),
  h(Card, { title: '映射边界', muted: '首版不新增对象模型表' }, () => h('p', '本页展示演示映射关系，后续由 Domain Core 根据字段审核结果生成并写入项目模型。'))
]))

const OpportunitiesPage = makePage((props) => h('div', { class: 'page-grid' }, [
  h(Card, { title: '机会卡片列表', muted: 'P08 仅已确认卡片进入后续页面' }, () => h('div', { class: 'card-list' }, props.opportunities.filter((item) => !props.businessRole || item.status === '已确认').map(opportunityCard))),
  h(Card, { title: '数量门槛', muted: 'standard 模式需确认 3-5 张卡片' }, () => h('p', '演示数据存在数量口径缺口，页面显示门槛但不伪造 Review 或确认数量。'))
]))

const OpportunityDetailPage = makePage((props) => {
  const opportunity = props.opportunities[0] || demoOpportunities[0]
  return h('div', { class: 'page-grid' }, [
    h(Card, { title: opportunity.title, muted: 'P09 机会卡片详情' }, () => table(['项目', '内容'], [
      ['业务问题', opportunity.issue],
      ['业务动作', opportunity.action],
      ['目标 KPI', opportunity.kpi],
      ['价值类型', opportunity.valueType],
      ['审核状态', opportunity.status]
    ])),
    h(Card, { title: '字段引用', muted: '报告只能引用已确认内容' }, () => pillList(opportunity.fields)),
    h(Card, { title: '数据缺口', muted: '进入 P10 深化' }, () => pillList(opportunity.dataGaps.length ? opportunity.dataGaps : ['暂无缺口']))
  ])
})

const DataGapsPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '数据缺口', muted: 'P10 区分必需、可选、增强字段' }, () => table(['需求', '重要性', '状态', '获取建议'], dataGaps.map((row) => [row.need, row.importance, row.status, row.suggestion]), true)),
  h(Card, { title: '处理原则', muted: '缺口不等于失败' }, () => h('p', '缺失字段用于形成验证路径和获取建议，不在首版直接触发自动补数或外部 ETL。'))
]))

const ValuationPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '价值估算', muted: 'P11 只能输出区间，不输出收益承诺' }, () => [
    table(['变量', '下界', '上界', '单位', '来源'], valueVariables.map((row) => [row.variable, row.lower, row.upper, row.unit, row.source])),
    h('div', { class: 'result-band' }, 'V = 8,000 - 94,500 CNY/年，仍需通过后续验证校准 DELTA_P。')
  ])
]))

const SimulationPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '规则型情景模拟', muted: 'P12 不能表述为统计因果结论' }, () => table(['项目', '基线', '情景'], [
    ['数据变化', '使用事件、处理结果和资源状态', '移除资源状态数据'],
    ['规则结果', '缺口状态包含 partial', '资源状态需求变为 missing'],
    ['就绪度', '保持当前区间', '不得提高'],
    ['价值区间', '使用当前区间', '重新计算并缩小或降低']
  ])),
  h(Card, { title: '审计提示', muted: '模拟结果仅用于验证假设' }, () => h('p', '本页不调用 LLM，不写 Review，不修改机会卡片确认状态。'))
]))

const ReportPage = makePage((props) => h('div', { class: 'page-grid' }, [
  h(Card, { title: '报告生成', muted: 'P13 客户版只能包含已确认内容' }, () => [
    h('div', { class: 'report-preview' }, [
      h('h3', `${context.value.name} 诊断摘要`),
      h('p', demoProject.goal),
      h('p', `确认机会：${props.opportunities[0]?.title || demoOpportunities[0].title}`),
      h('p', '价值区间：8,000 - 94,500 CNY/年，非收益承诺。')
    ]),
    h('div', { class: 'action-row' }, [
      h('button', { class: 'primary-action' }, '生成客户版报告'),
      h('button', { class: 'ghost-action' }, '导出 Excel 附件')
    ])
  ]),
  h(Card, { title: '过滤规则', muted: props.businessRole ? '当前为商务可见内容' : '内部可见' }, () => h('p', props.businessRole ? '候选卡片和内部 Review 理由已从预览中隐藏。' : '内部视图可检查字段、机会、价值变量和报告引用链。'))
]))

const AssetsPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '资产回写', muted: 'P14 首版为待接入状态' }, () => table(['资产类型', '候选内容', '状态'], [
    ['字段词典', 'processing_duration、resource_availability', '待人工确认'],
    ['机会卡片', '优化高优先级业务事件处理顺序', '待发布'],
    ['行业模板', '通用业务运营效率诊断', '待版本化']
  ])),
  h(Card, { title: '关闭条件', muted: '不能绕过资产处置闭环' }, () => h('p', '完整后端模型接入前，本页不真正关闭项目，不写 OperationAudit。'))
]))

const SettingsPage = makePage(() => h('div', { class: 'page-grid' }, [
  h(Card, { title: '系统设置', muted: 'P15 环境与规则只读检查' }, () => table(['项目', '状态'], [
    ['认证接口', '已接入'],
    ['Jobs 接口', '已接入'],
    ['Review 写入', '占位接口'],
    ['Project/Gate 模型', '待接入'],
    ['LLM 降级演示', llmMode.value]
  ])),
  h(Card, { title: '演示控制', muted: '用于验收降级状态' }, () => h('button', { class: 'secondary-action', onClick: () => runInference() }, '切换 LLM 状态'))
]))

const pages: Record<string, ReturnType<typeof defineComponent>> = {
  overview: OverviewPage,
  brief: BriefPage,
  import: ImportPage,
  'field-review': FieldReviewPage,
  objects: ObjectsPage,
  opportunities: OpportunitiesPage,
  'opportunity-detail': OpportunityDetailPage,
  'data-gaps': DataGapsPage,
  valuation: ValuationPage,
  simulation: SimulationPage,
  report: ReportPage,
  assets: AssetsPage,
  settings: SettingsPage
}

const currentComponent = computed(() => pages[pageId.value] || OverviewPage)

function emitRunInference() {
  runInference()
}

function metric(label: string, value: string) {
  return h('div', { class: 'metric-card' }, [h('span', label), h('strong', value)])
}

function gate(id: string, title: string, status: string, detail: string) {
  return h('div', { class: 'gate-card' }, [
    h('span', id),
    h('strong', title),
    h('em', status),
    h('small', detail)
  ])
}

function table(headers: string[], rows: string[][], decorateStatus = false) {
  return h('div', { class: 'table-wrap' }, h('table', [
    h('thead', h('tr', headers.map((header) => h('th', header)))),
    h('tbody', rows.map((row) => h('tr', row.map((cell, index) => h('td', index === 2 && decorateStatus ? [h('span', { class: ['status-pill', tagClass(cell)] }, cell)] : cell)))))
  ]))
}

function fieldTable(rows: DemoField[]) {
  return table(['字段名', '来源', '主标签', '用途', '状态'], rows.map((row) => [row.name, row.source, row.tag, row.use, row.status]))
}

function pillList(items: string[]) {
  return h('div', { class: 'pill-list' }, items.map((item) => h('span', { class: 'status-pill' }, item)))
}

function opportunityCard(item: DemoOpportunity) {
  return h('div', { class: 'opportunity-card' }, [
    h('div', { class: 'panel-head' }, [
      h('div', [h('h3', item.title), h('p', item.issue)]),
      h('span', { class: ['status-pill', item.status === '已确认' ? 'success' : 'warning'] }, item.status)
    ]),
    h('p', item.action),
    h('div', { class: 'pill-list' }, item.fields.map((field) => h('span', field)))
  ])
}

onMounted(loadJob)
</script>
