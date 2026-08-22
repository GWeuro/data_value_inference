<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">交付闭环 · GATE-04</div>
        <h1>报告生成</h1>
        <p>从已确认快照生成内部报告。客户版导出仍由 GATE-04 和报告准入结果控制。</p>
      </div>
      <div class="actions">
        <button class="btn" type="button" :disabled="loading" @click="loadReports">刷新</button>
        <button class="btn primary" type="button" :disabled="generating" @click="generateReport">{{ generating ? '生成中...' : '生成报告' }}</button>
      </div>
    </div>

    <div class="notice">
      <div>
        <strong>{{ gate04?.passed ? 'GATE-04 已通过' : '客户版导出暂未开放' }}</strong>
        <p>{{ gate04Message }}</p>
      </div>
      <div class="tag-row">
        <span class="tag" :class="gate04?.passed ? 'pass' : 'locked'">{{ gate04?.passed ? '可继续交付' : '客户版锁定' }}</span>
      </div>
    </div>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>报告版本</h2>
          <p>仅展示后端真实报告记录，不伪造快照 ID、文件元数据或审核人。</p>
        </div>
        <span class="tag mono">{{ reports.length }} 份报告</span>
      </div>
      <div class="section-body">
        <div v-if="loading" class="empty-box">正在加载报告...</div>
        <div v-else-if="error" class="notice">{{ error }}</div>
        <div v-else-if="reports.length === 0" class="empty-box">
          <strong>暂无报告</strong>
          <p>点击“生成报告”创建内部草稿。生成内容仍需后续准入和人工确认。</p>
        </div>
        <table v-else>
          <thead>
            <tr>
              <th>标题</th>
              <th>状态</th>
              <th>内容摘要</th>
              <th>创建时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="report in reports" :key="report.id">
              <td><strong>{{ report.title }}</strong></td>
              <td><span class="tag" :class="report.status === 'published' ? 'pass' : 'waiting'">{{ report.status }}</span></td>
              <td>{{ report.content || '-' }}</td>
              <td>{{ report.createdAt || '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../../services/api'
import type { GateStatus } from '../../types'

interface ReportItem {
  id: string
  title: string
  content: string
  status: string
  createdAt?: string
}

const props = defineProps<{
  projectId: string
  gates: GateStatus[]
}>()

const reports = ref<ReportItem[]>([])
const loading = ref(false)
const generating = ref(false)
const error = ref('')

const gate04 = computed(() => props.gates.find(gate => gate.code === 'GATE-04'))
const gate04Message = computed(() => {
  if (!gate04.value) return '未收到后端 GATE-04 状态。'
  if (gate04.value.passed) return '报告与资产基线已满足。'
  return gate04.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-04 未通过。'
})

async function loadReports() {
  loading.value = true
  error.value = ''
  try {
    reports.value = await api.getReports(props.projectId)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '报告加载失败'
  } finally {
    loading.value = false
  }
}

async function generateReport() {
  generating.value = true
  error.value = ''
  try {
    await api.generateReport(props.projectId)
    await loadReports()
  } catch (err) {
    error.value = err instanceof Error ? err.message : '报告生成失败'
  } finally {
    generating.value = false
  }
}

onMounted(loadReports)
</script>
