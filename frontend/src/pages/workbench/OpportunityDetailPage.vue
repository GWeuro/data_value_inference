<template>
  <div class="page-grid">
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
</template>
<script setup lang="ts">
import { computed } from 'vue'
import Card from '../../components/Card.vue'
import { demoOpportunities } from '../../data/demoProject'
import type { DemoOpportunity } from '../../types'
const props = defineProps<{ opportunities: DemoOpportunity[] }>()
const opportunity = computed(() => props.opportunities[0] || demoOpportunities[0])
const gaps = computed(() => opportunity.value.dataGaps.length ? opportunity.value.dataGaps : ['暂无缺口'])
</script>