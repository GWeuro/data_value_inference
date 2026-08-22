<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>业务对象映射</h1>
        <p>业务对象候选 API 尚未接入；本页不展示伪造对象映射结果。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/field-review`">返回字段审核</RouterLink>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/overview#gates`">查看 GATE-01</RouterLink>
      </div>
    </div>

    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>{{ gate01?.passed ? 'GATE-01 已通过' : 'GATE-01 尚未通过' }}</strong>
        <p>{{ gate01Message }}</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>对象映射候选</h2>
        <span class="tag warning">API 未接入</span>
      </div>
      <div class="empty-box">
        <strong>暂无真实 BusinessObject 列表接口</strong>
        <p>后续接入后，本页应展示对象候选、字段引用、冲突和逐对象 Review 操作。</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { GateStatus } from '../../types'

const props = defineProps<{
  projectId: string
  gates: GateStatus[]
}>()

const gate01 = computed(() => props.gates.find(gate => gate.code === 'GATE-01'))
const gate01Message = computed(() => {
  if (!gate01.value) return '未收到后端 GATE-01 状态。'
  if (gate01.value.passed) return '字段与标签基线已满足。'
  return gate01.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-01 未通过。'
})
</script>
