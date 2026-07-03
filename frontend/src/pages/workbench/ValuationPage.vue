<template>
  <div class="page-grid">
    <Card title="价值估算" muted="P11 只能输出区间，不输出收益承诺">
      <div class="table-wrap">
        <table>
          <thead><tr><th>变量</th><th>下界</th><th>上界</th><th>单位</th><th>来源</th></tr></thead>
          <tbody>
            <tr v-for="row in valueVariables" :key="row.variable">
              <td>{{ row.variable }}</td><td>{{ row.lower }}</td><td>{{ row.upper }}</td><td>{{ row.unit }}</td><td>{{ row.source }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="result-band">V = 8,000 - 94,500 CNY/年，仍需通过后续验证校准 DELTA_P。</div>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject, ref, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'

const projectContext = inject('projectContext') as any
const valueVariables = ref<any[]>([])

async function loadData() {
  if (!projectContext.value?.id) return
  valueVariables.value = await api.getValuationVariables(projectContext.value.id)
}

onMounted(loadData)
</script>