<template>
  <div>
    <!-- Topbar -->
    <header class="topbar" aria-label="项目上下文栏">
      <RouterLink class="brand" to="/projects">
        <strong>唯识数据价值诊断工作台</strong>
        <span>Alpha · 内部交付工作台</span>
      </RouterLink>
      <div class="top-context">
        <span class="context-project">{{ context.name || '加载中…' }}</span>
        <span class="context-chip">客户 <b>{{ context.clientName || '—' }}</b></span>
        <span class="context-chip">交付模式 <b>{{ context.deliveryMode || '—' }}</b></span>
        <span class="context-chip">阶段 <b>{{ context.stage || '—' }}</b></span>
        <span class="context-chip"><span class="indicator" :class="llmMode"></span>LLM <b>{{ llmMode }}</b></span>
        <span class="context-chip">角色 <b>{{ role }}</b></span>
      </div>
    </header>

    <!-- Sidebar -->
    <aside class="sidebar" aria-label="项目流程导航">
      <div class="sidebar-title">项目入口</div>
      <RouterLink class="nav-item" to="/projects">
        <span class="nav-index">←</span>
        <span class="nav-label">返回项目列表</span>
        <span class="nav-state available"></span>
      </RouterLink>

      <div class="sidebar-title">项目流程</div>
      <RouterLink
        v-for="step in navSteps"
        :key="step.id"
        class="nav-item no-index"
        :class="{ current: step.id === pageId, locked: step.locked }"
        :to="step.path"
      >
        <span class="nav-label">{{ step.title }}</span>
        <span class="nav-state" :class="navStateClass(step)"></span>
      </RouterLink>

      <div class="sidebar-title">系统</div>
      <RouterLink class="nav-item no-index" :class="{ current: pageId === 'settings' }" :to="`/projects/${projectId}/settings`">
        <span class="nav-label">系统设置</span>
        <span class="nav-state available"></span>
      </RouterLink>

      <div class="sidebar-legend">
        <strong>流程状态</strong>
        <div class="legend-row"><span class="nav-state current"></span> 当前页面</div>
        <div class="legend-row"><span class="nav-state completed"></span> 已完成</div>
        <div class="legend-row"><span class="nav-state available"></span> 可访问</div>
        <div class="legend-row"><span class="nav-state locked"></span> 前置条件未满足</div>
      </div>
    </aside>

    <!-- Main content area -->
    <main class="main with-sidebar" id="page-top">
      <!-- Error banner -->
      <div v-if="error" class="alert danger" style="margin-bottom:14px">
        <div class="alert-icon">✕</div>
        <div class="alert-body">
          <strong>状态聚合失败</strong>
          <p>{{ error }} <button class="btn sm" style="margin-left:8px" @click="loadData">重新请求</button></p>
        </div>
      </div>

      <RouterView
        :context="context"
        :job="job"
        :fields="fields"
        :opportunities="opportunities"
        :gates="gates"
        :business-role="isBusinessRole"
        :loading="loading"
        :running-inference="runningInference"
        :project-id="projectId"
        @run-inference="runInference"
        @refresh-data="loadData"
      />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch, onMounted, provide } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../services/api'
import type { GateStatus, JobDetail, Field, Opportunity, Project } from '../types'

const route = useRoute()
const job = ref<JobDetail | null>(null)
const loading = ref(false)
const runningInference = ref(false)
const error = ref('')
const projectContext = ref<Project | null>(null)
const fields = ref<Field[]>([])
const opportunities = ref<Opportunity[]>([])
const gates = ref<GateStatus[]>([])

const role = ref(localStorage.getItem('workbench_role') || '产品/知识工程师')
const llmMode = ref<'enabled' | 'degraded'>('enabled')

const projectId = computed(() => String(route.params.id || 'demo-project'))
const pageId = computed(() => String(route.name || 'overview'))
const isRealProject = computed(() => projectId.value !== 'demo-project')
const isBusinessRole = computed(() => role.value === '商务人员')

const context = computed(() => {
  if (!projectContext.value) return { name: '', clientName: '', industry: '', deliveryMode: '', stage: '' } as any
  return {
    ...projectContext.value,
    id: projectId.value,
    clientName: projectContext.value.client || '',
    deliveryMode: projectContext.value.deliveryMode || '',
    name: job.value?.name || projectContext.value.name,
    stage: job.value?.status === 'succeeded' ? 'cards_confirmed' : projectContext.value.stage
  }
})

interface NavStep {
  id: string
  title: string
  path: string
  locked: boolean
  completed: boolean
}

const navSteps = computed<NavStep[]>(() => {
  const gate01Passed = isGatePassed('GATE-01')
  const gate02Passed = isGatePassed('GATE-02')
  const gate03Passed = isGatePassed('GATE-03')
  const gate04Passed = isGatePassed('GATE-04')
  const steps = [
    { id: 'overview', title: '项目详情首页', locked: false, completed: false },
    { id: 'brief', title: '业务简报', locked: false, completed: gate01Passed },
    { id: 'import', title: '字段导入', locked: false, completed: gate01Passed },
    { id: 'field-review', title: '字段审核', locked: false, completed: gate01Passed },
    { id: 'objects', title: '业务对象映射', locked: false, completed: gate01Passed },
    { id: 'opportunities', title: '机会卡片列表', locked: !gate01Passed, completed: gate02Passed },
    { id: 'opportunity-detail', title: '机会卡片详情', locked: !gate01Passed, completed: gate02Passed },
    { id: 'data-gaps', title: '数据缺口', locked: !gate02Passed, completed: gate03Passed },
    { id: 'valuation', title: '价值估算', locked: !gate02Passed, completed: gate03Passed },
    { id: 'simulation', title: '情景模拟', locked: !gate03Passed, completed: gate04Passed },
    { id: 'report', title: '报告生成', locked: !gate03Passed, completed: gate04Passed },
    { id: 'assets', title: '资产回写', locked: !gate04Passed, completed: gate04Passed },
  ]
  return steps.map(s => ({
    ...s,
    path: `/projects/${projectId.value}/${s.id}`
}))
})

function isGatePassed(code: string): boolean {
  const gate = gates.value.find(item => item.code === code)
  return Boolean(gate?.passed)
}

function navStateClass(step: NavStep): string {
  if (step.id === pageId.value) return 'current'
  if (step.completed) return 'completed'
  if (step.locked) return 'locked'
  return 'available'
}

watch(role, (value) => localStorage.setItem('workbench_role', value))
watch(() => route.fullPath, loadData)

provide('projectContext', context)
provide('isRealProject', isRealProject)
provide('llmMode', llmMode)
provide('projectId', projectId)
provide('gates', gates)

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    projectContext.value = await api.getProjectContext(projectId.value)
    if (isRealProject.value) {
      job.value = await api.getJob(projectId.value)
    } else {
      job.value = null
    }
    fields.value = await api.getFields(job.value, projectId.value)
    opportunities.value = await api.getOpportunities(job.value, projectId.value)
    gates.value = (await api.getGates(projectId.value)).gates
  } catch (err) {
    error.value = err instanceof Error ? err.message : '状态加载失败'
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
    await loadData()
  } catch (err) {
    error.value = err instanceof Error ? err.message : '推理执行失败'
  } finally {
    runningInference.value = false
  }
}

onMounted(loadData)
</script>
