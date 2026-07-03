<template>
  <div class="page-grid" v-if="opportunity">
    <Card :title="opportunity.title" muted="P09 机会卡片详情">
      <div class="table-wrap">
        <table>
          <thead><tr><th>项目</th><th>内容</th></tr></thead>
          <tbody>
            <tr><td>业务问题</td><td>{{ opportunity.issue }}</td></tr>
            <tr><td>业务动作</td><td>{{ opportunity.action }}</td></tr>
            <tr><td>目标 KPI</td><td>{{ opportunity.kpi }}</td></tr>
            <tr><td>价值类型</td><td>{{ opportunity.valueType }}</td></tr>
            <tr><td>审核状态</td><td>{{ opportunity.status }}</td></tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="字段引用" muted="报告只能引用已确认内容">
      <div class="pill-list">
        <span v-for="f in opportunity.fields" :key="f" class="status-pill">{{ f }}</span>
      </div>
    </Card>
    <Card title="数据缺口" muted="进入 P10 深化">
      <div class="pill-list">
        <span v-for="g in gaps" :key="g" class="status-pill">{{ g }}</span>
      </div>
    </Card>
  </div>
  <div v-else class="empty-state">加载中或无可用卡片...</div>
</template>
<script setup lang="ts">
import { inject, ref, computed, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'
import { demoOpportunities } from '../../data/demoProject'
import type { Opportunity } from '../../types'

const projectContext = inject('projectContext') as any
const opportunity = ref<any>(null)

const gaps = computed(() => {
  if (!opportunity.value) return ['暂无缺口']
  return opportunity.value.dataGaps?.length ? opportunity.value.dataGaps : ['暂无缺口']
})

async function loadData() {
  if (!projectContext.value?.id) return
  const opps = await api.getOpportunities(projectContext.value)
  // Display the first confirmed one, or fallback to first one
  const confirmed = opps.filter((o: any) => o.status === 'confirmed')
  opportunity.value = confirmed.length > 0 ? confirmed[0] : opps[0]
}

onMounted(loadData)
</script>