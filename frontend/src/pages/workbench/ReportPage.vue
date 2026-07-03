<template>
  <div class="page-grid">
    <Card title="报告生成" muted="P13 客户版只能包含已确认内容">
      <div v-if="loading" class="empty-state">加载中...</div>
      <div v-else-if="reports.length === 0" class="empty-state">暂无报告</div>
      <div v-else class="report-preview">
        <h3>{{ reports[0].title }}</h3>
        <p style="white-space: pre-wrap;">{{ reports[0].content }}</p>
      </div>
      <div class="action-row" style="margin-top: 1rem;">
        <button class="primary-action" @click="generateReport" :disabled="loading">生成客户版报告</button>
        <button class="ghost-action" :disabled="reports.length === 0">导出 Excel 附件</button>
      </div>
    </Card>
    <Card title="过滤规则" :muted="businessRole ? '当前为商务可见内容' : '内部可见'">
      <p v-if="businessRole">候选卡片和内部 Review 理由已从预览中隐藏。</p>
      <p v-else>内部视图可检查字段、机会、价值变量和报告引用链。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject, ref, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'
import type { Opportunity } from '../../types'

const props = defineProps<{ opportunities: Opportunity[], businessRole: boolean }>()
const projectContext = inject('projectContext') as any
const reports = ref<any[]>([])
const loading = ref(false)

async function loadData() {
  if (!projectContext.value?.id) return
  loading.value = true
  reports.value = await api.getReports(projectContext.value.id)
  loading.value = false
}

async function generateReport() {
  if (!projectContext.value?.id) return
  loading.value = true
  await api.generateReport(projectContext.value.id)
  await loadData()
}

onMounted(loadData)
</script>