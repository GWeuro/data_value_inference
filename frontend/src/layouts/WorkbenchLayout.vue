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

      <RouterView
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
import { computed, ref, watch, onMounted, provide } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../services/api'
import type { FlowStep, JobDetail } from '../types'
import { demoProject, fieldsFromJob, opportunitiesFromJob, flowSteps } from '../data/demoProject'

const route = useRoute()
const job = ref<JobDetail | null>(null)
const loading = ref(false)
const runningInference = ref(false)
const error = ref('')
const role = ref(localStorage.getItem('workbench_role') || demoProject.role)
const llmMode = ref<'enabled' | 'degraded'>('enabled')

const projectId = computed(() => String(route.params.id || demoProject.id))
const pageId = computed(() => String(route.name || 'overview'))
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

// Provide context to child pages if needed
provide('projectContext', context)
provide('isRealProject', isRealProject)
provide('llmMode', llmMode)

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

onMounted(loadJob)
</script>
