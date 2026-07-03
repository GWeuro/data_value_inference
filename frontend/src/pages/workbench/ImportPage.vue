<template>
  <div class="page-grid">
    <Card title="字段导入" muted="P05 优先读取真实任务输入">
      <pre v-if="job" class="code-block">{{ job.raw_input }}</pre>
      <div v-else class="empty-state">演示项目使用预置字段清单。</div>
      <div class="action-row">
        <button class="primary-action" :disabled="runningInference" @click="emit('run-inference')">
          {{ runningInference ? '推理中...' : (isRealProject ? '运行真实推理' : '切换 LLM 降级演示') }}
        </button>
      </div>
    </Card>
    <Card title="字段预览" muted="字段分隔支持换行、逗号、分号、顿号">
      <div class="table-wrap">
        <table>
          <thead><tr><th>字段名</th><th>来源</th><th>主标签</th><th>用途</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="row in fields" :key="row.name">
              <td>{{ row.name }}</td><td>{{ row.source }}</td><td>{{ row.tag }}</td><td>{{ row.use }}</td>
              <td><span :class="['status-pill', tagClass(row.status)]">{{ row.status }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject } from 'vue'
import Card from '../../components/Card.vue'
import type { JobDetail, DemoField, DemoOpportunity } from '../../types'
const props = defineProps<{ job: JobDetail | null, fields: DemoField[], runningInference: boolean }>()
const emit = defineEmits<{ (e: 'run-inference'): void }>()
const isRealProject = inject('isRealProject') as any
function tagClass(status: string) {
  if (['已确认', 'available', 'succeeded'].includes(status)) return 'success'
  if (['部分可用', 'partial', '候选', 'pending'].includes(status)) return 'warning'
  if (['缺失', 'missing', 'failed'].includes(status)) return 'danger'
  return ''
}
</script>