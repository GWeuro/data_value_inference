<template>
  <div class="page-grid">
    <Card title="项目摘要" muted="P03 项目详情首页">
      <div class="metric-grid">
        <div class="metric-card"><span>当前阶段</span><strong>{{ context.stage }}</strong></div>
        <div class="metric-card"><span>确认字段</span><strong>{{ fields.filter(f => f.status === '已确认').length }}</strong></div>
        <div class="metric-card"><span>机会卡片</span><strong>{{ opportunities.length }}</strong></div>
        <div class="metric-card"><span>当前角色</span><strong>{{ role }}</strong></div>
      </div>
    </Card>
    <Card title="四个闸门" muted="只读展示，不能在 P03 直接通过">
      <div class="gate-grid">
        <div class="gate-card"><span>GATE-01</span><strong>业务简报完整</strong><em>通过</em><small>Review 可追溯</small></div>
        <div class="gate-card"><span>GATE-02</span><strong>确认 3-5 张卡片</strong><em>演示态</em><small>数量口径待完整后端模型</small></div>
        <div class="gate-card"><span>GATE-03</span><strong>报告仅含确认内容</strong><em>可进入</em><small>P13 客户版过滤候选</small></div>
        <div class="gate-card"><span>GATE-04</span><strong>资产处置闭环</strong><em>锁定</em><small>进入 P14 后处理</small></div>
      </div>
    </Card>
    <Card title="最近审核" :muted="businessRole ? '商务视图隐藏内部理由' : 'Review 只追加不可修改'">
      <div v-if="businessRole" class="empty-state">商务角色不可查看内部审核理由。</div>
      <div v-else class="table-wrap">
        <table>
          <thead><tr><th>对象类型</th><th>对象名称</th><th>动作</th><th>审核人</th><th>理由</th></tr></thead>
          <tbody>
            <tr v-for="(row, idx) in reviewRows" :key="idx">
              <td>{{ row.object }}</td><td>{{ row.name }}</td><td>{{ row.action }}</td><td>{{ row.reviewer }}</td><td>{{ row.reason }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="推荐下一步" muted="由 Domain Core 返回前先使用演示流程">
      <p>继续进入机会卡片详情，确认已选机会的数据缺口、价值区间和报告输出。</p>
      <RouterLink class="secondary-action" :to="`/projects/${route.params.id}/opportunity-detail`">进入 P09</RouterLink>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject } from 'vue'
import { useRoute } from 'vue-router'
import Card from '../../components/Card.vue'
import { reviewRows, demoProject } from '../../data/demoProject'
import type { JobDetail, DemoField, DemoOpportunity } from '../../types'
const route = useRoute()
const props = defineProps<{
  job: JobDetail | null
  fields: DemoField[]
  opportunities: DemoOpportunity[]
  businessRole: boolean
  loading: boolean
  runningInference: boolean
}>()
const context = inject('projectContext') as any
const role = localStorage.getItem('workbench_role') || demoProject.role
</script>