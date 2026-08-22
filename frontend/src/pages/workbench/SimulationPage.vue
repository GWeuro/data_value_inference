<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>情景模拟页</h1>
        <p>规则型模拟运行记录尚未接入前端 API；本页只展示 GATE-03 阻塞与恢复入口。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/valuation`">返回价值估算</RouterLink>
        <button class="btn primary" type="button" :disabled="running" @click="run">{{ running ? '运行中...' : '运行规则模拟' }}</button>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/overview#gates`">查看闸门</RouterLink>
      </div>
    </div>

    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>{{ gate03?.passed ? 'GATE-03 已通过' : 'GATE-03 阻塞' }}</strong>
        <p>{{ gate03Message }}</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>模拟结果</h2>
        <span class="tag info">{{ runs.length }} 次运行</span>
      </div>
      <div class="empty-box">
        <strong v-if="runs.length === 0">暂无模拟运行</strong>
        <p v-else>{{ runs[0].output?.result || '已生成规则型模拟结果' }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../../services/api'
import type { GateStatus } from '../../types'

const props = defineProps<{
  projectId: string
  gates: GateStatus[]
}>()
const runs = ref<any[]>([])
const running = ref(false)
async function load() { runs.value = await api.getSimulationRuns(props.projectId) }
async function run() { running.value = true; try { await api.createSimulationRun(props.projectId); await load() } finally { running.value = false } }
onMounted(load)

const gate03 = computed(() => props.gates.find(gate => gate.code === 'GATE-03'))
const gate03Message = computed(() => {
  if (!gate03.value) return '未收到后端 GATE-03 状态。'
  if (gate03.value.passed) return '可接入规则型模拟运行。'
  return gate03.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-03 未通过。'
})
</script>
