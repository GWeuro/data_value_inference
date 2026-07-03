<template>
  <div class="page-grid">
    <Card title="字段审核" muted="P06 字段状态不能绕过人工审核">
      <div v-if="loading" class="empty-state">正在加载字段...</div>
      <div v-else class="table-wrap">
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
      <div class="action-row">
        <button class="primary-action" :disabled="runningInference" @click="emit('run-inference')">
          {{ runningInference ? '推理中...' : '运行/刷新推理' }}
        </button>
        <span class="muted">确认动作首版为演示态，不写入 Review。</span>
      </div>
    </Card>
    <Card title="单字段价值图谱" muted="真实推理结果优先，否则显示演示数据">
      <div class="table-wrap">
        <table>
          <thead><tr><th>字段</th><th>标准化含义</th><th>标签</th><th>置信度</th><th>依据</th></tr></thead>
          <tbody>
            <tr v-for="row in singleRows" :key="row.raw_field">
              <td>{{ row.raw_field }}</td><td>{{ row.normalized_meaning }}</td>
              <td>{{ row.value_tags.join('、') }}</td><td>{{ Math.round(row.confidence * 100) }}%</td><td>{{ row.reasoning }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { computed } from 'vue'
import Card from '../../components/Card.vue'
import { singleFieldRows } from '../../data/demoProject'
import type { JobDetail, DemoField } from '../../types'
const props = defineProps<{ job: JobDetail | null, fields: DemoField[], loading: boolean, runningInference: boolean }>()
const emit = defineEmits<{ (e: 'run-inference'): void }>()
const singleRows = computed(() => singleFieldRows(props.job))
function tagClass(status: string) {
  if (['已确认', 'available', 'succeeded'].includes(status)) return 'success'
  if (['部分可用', 'partial', '候选', 'pending'].includes(status)) return 'warning'
  if (['缺失', 'missing', 'failed'].includes(status)) return 'danger'
  return ''
}
</script>