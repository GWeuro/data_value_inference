<template>
  <div class="page-grid">
    <Card title="报告生成" muted="P13 客户版只能包含已确认内容">
      <div class="report-preview">
        <h3>{{ context?.name }} 诊断摘要</h3>
        <p>{{ demoProject.goal }}</p>
        <p>确认机会：{{ opportunities[0]?.title || demoOpportunities[0].title }}</p>
        <p>价值区间：8,000 - 94,500 CNY/年，非收益承诺。</p>
      </div>
      <div class="action-row">
        <button class="primary-action">生成客户版报告</button>
        <button class="ghost-action">导出 Excel 附件</button>
      </div>
    </Card>
    <Card title="过滤规则" :muted="businessRole ? '当前为商务可见内容' : '内部可见'">
      <p v-if="businessRole">候选卡片和内部 Review 理由已从预览中隐藏。</p>
      <p v-else>内部视图可检查字段、机会、价值变量和报告引用链。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject } from 'vue'
import Card from '../../components/Card.vue'
import { demoProject, demoOpportunities } from '../../data/demoProject'
import type { DemoOpportunity } from '../../types'
const props = defineProps<{ opportunities: DemoOpportunity[], businessRole: boolean }>()
const context = inject('projectContext') as any
</script>