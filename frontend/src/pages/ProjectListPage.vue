<template>
  <main class="page-shell">
    <header class="topbar">
      <div>
        <p class="eyebrow">P01 项目列表页</p>
        <h1>诊断项目</h1>
      </div>
      <div class="topbar-actions">
        <button class="ghost-action" @click="refresh">刷新</button>
        <RouterLink class="primary-action" to="/projects/new">新建项目</RouterLink>
        <button class="ghost-action" @click="logout">退出</button>
      </div>
    </header>

    <section class="status-banner">
      <strong>半真实接口</strong>
      <span>P01 使用真实 `/api/v1/jobs`，同时保留演示项目用于完整浏览 15 页。</span>
    </section>

    <section class="content-grid two">
      <article class="panel prominent">
        <div class="panel-head">
          <div>
            <h2>{{ demoProject.name }}</h2>
            <p>{{ demoProject.client }} · {{ demoProject.industry }} · {{ demoProject.stage }}</p>
          </div>
          <span class="status-pill success">演示项目</span>
        </div>
        <p>{{ demoProject.goal }}</p>
        <RouterLink class="secondary-action" :to="`/projects/${demoProject.id}/overview`">打开 15 页流程</RouterLink>
      </article>

      <article class="panel">
        <h2>真实任务</h2>
        <p class="muted">这些任务来自后端 jobs 接口，可用于 P05/P06 的字段导入与审核。</p>
        <div v-if="loading" class="empty-state">正在加载任务...</div>
        <div v-else-if="error" class="error-box">{{ error }}</div>
        <div v-else-if="projects.length === 0" class="empty-state">暂无真实任务，先创建一个字段推理任务。</div>
        <div v-else class="list-stack">
          <div v-for="proj in projects" :key="proj.id" class="list-row">
            <div>
              <strong>{{ proj.name }}</strong>
              <span>{{ proj.client_name }} · {{ proj.industry }} · {{ formatDate(proj.created_at) }}</span>
            </div>
            <div class="row-actions">
              <span class="status-pill">{{ proj.stage }}</span>
              <RouterLink class="text-link" :to="`/projects/${proj.id}/overview`">进入</RouterLink>
            </div>
          </div>
        </div>
      </article>
    </section>
  </main>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../services/api'
import { demoProject } from '../data/demoProject'
import type { JobSummary } from '../types'

const router = useRouter()
const projects = ref<any[]>([])
const loading = ref(false)
const error = ref('')

function formatDate(value: string) {
  return new Date(value).toLocaleString('zh-CN')
}

async function refresh() {
  loading.value = true
  error.value = ''
  try {
    projects.value = (await api.listProjects()).items
  } catch (err) {
    error.value = err instanceof Error ? err.message : '任务加载失败'
  } finally {
    loading.value = false
  }
}

function logout() {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('auth_user')
  router.push('/login')
}

onMounted(refresh)
</script>
