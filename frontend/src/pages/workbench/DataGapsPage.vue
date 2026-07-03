<template>
  <div class="page-grid">
    <Card title="数据缺口" muted="P10 区分必需、可选、增强字段">
      <div class="table-wrap">
        <table>
          <thead><tr><th>需求</th><th>重要性</th><th>状态</th><th>获取建议</th></tr></thead>
          <tbody>
            <tr v-for="row in dataGaps" :key="row.need">
              <td>{{ row.need }}</td><td>{{ row.importance }}</td>
              <td><span :class="['status-pill', tagClass(row.status)]">{{ row.status }}</span></td>
              <td>{{ row.suggestion }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="处理原则" muted="缺口不等于失败">
      <p>缺失字段用于形成验证路径和获取建议，不在首版直接触发自动补数或外部 ETL。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject, ref, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'

const projectContext = inject('projectContext') as any
const dataGaps = ref<any[]>([])

async function loadData() {
  if (!projectContext.value?.id) return
  dataGaps.value = await api.getDataGaps(projectContext.value.id)
}

function tagClass(status: string) {
  if (['缺失', 'missing'].includes(status)) return 'danger'
  if (['部分可用', 'partial'].includes(status)) return 'warning'
  return ''
}

onMounted(loadData)
</script>