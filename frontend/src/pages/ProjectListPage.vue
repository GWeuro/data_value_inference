<template>
  <div class="project-list-page">
    <header class="topbar" role="banner">
      <RouterLink class="brand" to="/projects">
        <strong>唯识数据价值诊断</strong>
        <span>工作台 Alpha</span>
      </RouterLink>
      <div class="top-context end">
        <span class="context-chip">角色: <b>{{ role }}</b></span>
        <span class="context-chip"><span class="indicator enabled"></span>LLM <b>enabled</b></span>
      </div>
    </header>

    <main class="main" role="main">
      <div class="page-head">
        <div>
          <h1>项目列表页</h1>
          <p>查看可访问项目、交付阶段、阻塞项和下一步，进入项目工作区。</p>
        </div>
        <div class="actions">
          <button class="btn" type="button" @click="loadProjects">刷新</button>
          <RouterLink class="btn primary" to="/projects/new">+ 创建项目</RouterLink>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="card" style="text-align:center;padding:40px">
        <p>正在加载项目列表…</p>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="alert danger">
        <div class="alert-icon">✕</div>
        <div class="alert-body">
          <strong>项目列表加载失败</strong>
          <p>{{ error }} <button class="btn sm" style="margin-left:8px" @click="loadProjects">重试</button></p>
        </div>
      </div>

      <!-- Empty state -->
      <template v-else-if="projects.length === 0 && !hasFilter">
        <div class="empty-state">
          <div class="icon">📋</div>
          <h3>尚无项目</h3>
          <p>请创建一个诊断项目开始使用工作台。</p>
          <RouterLink class="btn primary" to="/projects/new">+ 创建项目</RouterLink>
        </div>
      </template>

      <!-- Main state: has projects -->
      <template v-else>
        <!-- 顶部指标摘要 -->
        <div class="summary-grid project-summary-grid">
          <div class="summary-card">
            <div class="value">{{ projects.length }}</div>
            <div class="label">项目总数</div>
          </div>
          <div class="summary-card stage-summary-card">
            <div class="value stage-summary-value" :title="stageDistribution">{{ stageDistribution }}</div>
            <div class="label">阶段分布</div>
          </div>
          <div class="summary-card">
            <div class="value" :style="{ color: blockerCount > 0 ? 'var(--danger)' : 'var(--text)' }">{{ blockerCount }}</div>
            <div class="label">堵塞项数</div>
          </div>
        </div>

        <!-- 筛选区 -->
        <div class="filter-bar">
          <div class="form-group">
            <label>关键词</label>
            <input v-model="filters.keyword" type="text" placeholder="项目名称、客户标识..." style="min-width:140px">
          </div>
          <div class="form-group">
            <label>行业</label>
            <select v-model="filters.industry">
              <option value="">全部</option>
              <option>通用业务运营</option>
              <option>电力</option>
              <option>电力运检</option>
              <option>金融</option>
              <option>零售</option>
              <option>制造</option>
              <option>医疗</option>
            </select>
          </div>
          <div class="form-group">
            <label>交付模式</label>
            <select v-model="filters.deliveryMode">
              <option value="">全部</option>
              <option>standard</option>
              <option>demo</option>
            </select>
          </div>
          <div class="form-group">
            <label>项目阶段</label>
            <select v-model="filters.stage">
              <option value="">全部</option>
              <option v-for="s in allStages" :key="s">{{ s }}</option>
            </select>
          </div>
          <div class="filter-actions">
            <button class="btn sm" type="button" @click="applyFilter">筛选</button>
            <button class="btn sm" type="button" @click="clearFilter">清除</button>
          </div>
        </div>

        <!-- 筛选无结果 -->
        <div v-if="filteredProjects.length === 0 && hasFilter" class="alert warning">
          <div class="alert-body">
            <strong>筛选无匹配项目</strong>
            <p>当前筛选条件未找到匹配的项目。请调整筛选条件或 <button class="btn link" @click="clearFilter">清除筛选</button>。</p>
          </div>
        </div>

        <!-- 项目表格 -->
        <div v-if="filteredProjects.length > 0" class="card project-table-wrap">
          <table class="project-table">
            <thead>
              <tr>
                <th>项目名称</th>
                <th>客户脱敏标识</th>
                <th>行业</th>
                <th>交付模式</th>
                <th>当前阶段</th>
                <th>闸门进度</th>
                <th>阻塞项</th>
                <th>负责人</th>
                <th>更新时间</th>
                <th>下一步</th>
                <th style="width:80px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in filteredProjects" :key="p.id" class="clickable-row" @click="openProject(p.id)">
                <td><b>{{ p.name }}</b></td>
                <td><code style="color:var(--muted)">{{ p.client_name }}</code></td>
                <td>{{ p.industry }}</td>
                <td><span class="tag neutral">{{ p.delivery_mode }}</span></td>
                <td><span class="tag" :class="stageTagClass(p.stage)">{{ p.stage }}</span></td>
                <td>
                  <span class="gate-progress">
                    <span v-for="(g, i) in gateProgress(p.stage)" :key="i" class="gate-dot" :class="g"></span>
                    <span style="color:var(--muted);margin-left:4px">{{ gateLabel(p.stage) }}</span>
                  </span>
                </td>
                <td>
                  <span class="blocker-dot no-blocker"></span>0 项
                </td>
                <td>{{ p.owner || '—' }}</td>
                <td style="white-space:nowrap">{{ formatDate(p.updated_at) }}</td>
                <td><span class="tag" :class="nextStepClass(p.stage)">{{ nextStep(p.stage) }}</span></td>
                <td>
                  <RouterLink class="btn sm" :to="`/projects/${p.id}/overview`" @click.stop>打开</RouterLink>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </main>

    <!-- Toast -->
    <div class="toast" :class="{ show: toastVisible }" role="status">{{ toastMessage }}</div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../services/api'

const router = useRouter()
const loading = ref(false)
const error = ref('')
const toastVisible = ref(false)
const toastMessage = ref('')
const role = ref('产品/知识工程师')

interface ProjectItem {
  id: string
  name: string
  client_name: string
  industry: string
  delivery_mode: string
  stage: string
  owner: string
  updated_at: string
}

const projects = ref<ProjectItem[]>([])

const filters = ref({
  keyword: '',
  industry: '',
  deliveryMode: '',
  stage: ''
})

const allStages = [
  'brief_draft', 'draft', 'brief_confirmed', 'fields_imported', 'field_review_in_progress', 'fields_confirmed',
  'cards_generated', 'card_review_in_progress', 'cards_confirmed',
  'objects_mapped', 'analysis_in_review', 'analysis_confirmed', 'valuation_done',
  'simulation_completed', 'report_ready', 'report_in_review', 'report_confirmed', 'delivered', 'closed',
  'blocked', 'needs_revalidation', 'cancelled'
]

const stageSummaryLabels: Record<string, string> = {
  brief_draft: '简报草稿',
  draft: '简报草稿',
  brief_confirmed: '简报确认',
  fields_imported: '字段导入',
  field_review_in_progress: '字段审核',
  fields_confirmed: '字段确认',
  cards_generated: '卡片生成',
  card_review_in_progress: '卡片审核',
  cards_confirmed: '卡片确认',
  objects_mapped: '对象映射',
  analysis_in_review: '分析审核',
  analysis_confirmed: '分析确认',
  valuation_done: '估值完成',
  simulation_completed: '情景完成',
  report_ready: '报告就绪',
  report_in_review: '报告审核',
  report_confirmed: '报告确认',
  delivered: '已交付',
  closed: '已关闭',
  blocked: '已阻塞',
  needs_revalidation: '待复核',
  cancelled: '已取消'
}

const hasFilter = computed(() =>
  filters.value.keyword || filters.value.industry || filters.value.deliveryMode || filters.value.stage
)

const filteredProjects = computed(() => {
  let list = projects.value
  const f = filters.value
  if (f.keyword) list = list.filter(p => p.name.includes(f.keyword) || p.client_name.includes(f.keyword))
  if (f.industry) list = list.filter(p => p.industry === f.industry)
  if (f.deliveryMode) list = list.filter(p => p.delivery_mode === f.deliveryMode)
  if (f.stage) list = list.filter(p => p.stage === f.stage)
  return list
})

const stageDistribution = computed(() => {
  const counts = new Map<string, number>()
  projects.value.forEach((project) => {
    const label = stageSummaryLabels[project.stage] || project.stage
    counts.set(label, (counts.get(label) || 0) + 1)
  })
  return [...counts.entries()]
    .map(([label, count]) => `${label}×${count}`)
    .join(' · ') || '—'
})

const blockerCount = computed(() => 0) // Placeholder

function stageTagClass(stage: string) {
  if (['closed', 'report_ready'].includes(stage) || stage.includes('confirmed')) return 'confirmed'
  if (stage === 'draft' || stage === 'brief_draft' || stage.includes('in_progress') || stage.includes('in_review')) return 'warning'
  if (stage === 'blocked' || stage === 'cancelled') return 'failed'
  return 'info'
}

function gateProgress(stage: string): string[] {
  const order = ['brief_confirmed', 'fields_confirmed', 'cards_confirmed', 'analysis_confirmed']
  const scoreMap: Record<string, number> = {
    draft: 0,
    brief_draft: 0,
    brief_confirmed: 1,
    fields_imported: 1,
    field_review_in_progress: 1,
    fields_confirmed: 2,
    objects_mapped: 2,
    cards_generated: 2,
    card_review_in_progress: 2,
    cards_confirmed: 3,
    analysis_in_review: 3,
    analysis_confirmed: 4,
    valuation_done: 4,
    simulation_completed: 4,
    report_ready: 4,
    report_in_review: 4,
    report_confirmed: 4,
    delivered: 4,
    closed: 4
  }
  const score = scoreMap[stage] ?? 0
  return order.map((_, i) => {
    const gateNumber = i + 1
    if (gateNumber <= score) return 'passed'
    if (gateNumber === score + 1) return 'current'
    return 'future'
  })
}

function gateLabel(stage: string): string {
  const progress = gateProgress(stage)
  const passed = progress.filter(g => g === 'passed').length
  return `${passed}/${progress.length}`
}

function nextStepClass(stage: string) {
  if (stage === 'blocked') return 'failed'
  if (['closed', 'report_ready', 'report_confirmed'].includes(stage)) return 'confirmed'
  return 'info'
}

function nextStep(stage: string): string {
  if (stage === 'draft' || stage === 'brief_draft') return '填写简报'
  if (stage === 'brief_confirmed') return '导入字段'
  if (stage === 'fields_imported') return '审核字段'
  if (stage.includes('field')) return '审核字段'
  if (stage === 'objects_mapped' || stage === 'cards_generated') return '审核机会卡'
  if (stage === 'cards_confirmed') return '数据缺口'
  if (stage.includes('analysis')) return '价值估算'
  if (stage === 'valuation_done') return '生成报告'
  if (stage.includes('simulation')) return '生成报告'
  if (stage.includes('report')) return '资产回写'
  if (stage === 'closed') return '已关闭'
  return '继续'
}

function formatDate(dateStr: string): string {
  if (!dateStr) return '—'
  return dateStr.substring(0, 10)
}

function openProject(id: string) {
  router.push(`/projects/${id}/overview`)
}

function applyFilter() {
  showToast('已应用筛选条件')
}

function clearFilter() {
  filters.value = { keyword: '', industry: '', deliveryMode: '', stage: '' }
  showToast('已清除筛选条件')
}

function showToast(msg: string) {
  toastMessage.value = msg
  toastVisible.value = true
  setTimeout(() => { toastVisible.value = false }, 2500)
}

async function loadProjects() {
  loading.value = true
  error.value = ''
  try {
    const data = await api.listProjects()
    projects.value = data.items || []
  } catch (err) {
    error.value = err instanceof Error ? err.message : '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadProjects)
</script>

<style scoped>
.project-list-page .brand strong {
  font-size: 18px;
}

.project-list-page .brand span {
  font-size: 13px;
}

.project-list-page .main {
  font-size: 15px;
}

.project-list-page .page-head p {
  font-size: 14px;
}

.project-summary-grid {
  display: flex;
  align-items: stretch;
}

.project-summary-grid .summary-card {
  display: grid;
  flex: 0 0 160px;
  grid-template-rows: 50px 22px;
  align-content: center;
  min-height: 96px;
  padding: 10px 12px;
}

.project-summary-grid .stage-summary-card {
  flex-basis: 340px;
}

.project-summary-grid .summary-card .value {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
  font-size: 20px;
  line-height: 1.25;
}

.stage-summary-value {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.project-summary-grid .summary-card .label {
  margin-top: 0;
  font-size: 13px;
  line-height: 22px;
}

.project-list-page .form-group label {
  font-size: 13px;
}

.project-table-wrap {
  padding: 0;
  overflow-x: auto;
}

.project-table {
  min-width: 1460px;
  font-size: 14px;
}

.project-table th {
  font-size: 13px;
}

.project-table th,
.project-table td {
  white-space: nowrap;
  vertical-align: middle;
}

.project-table .tag,
.project-table .gate-progress {
  font-size: 13px;
}
</style>
