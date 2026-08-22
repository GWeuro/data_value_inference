<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>资产回写页</h1>
        <p>资产候选、审批和发布接口尚未接入；本页不展示伪造资产清单。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/report`">返回报告生成</RouterLink>
        <button class="btn primary" type="button" :disabled="publishing" @click="publish">{{ publishing ? '回写中...' : '确认资产回写' }}</button>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/overview#gates`">查看 GATE-04</RouterLink>
      </div>
    </div>

    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>{{ gate04?.passed ? 'GATE-04 已通过' : 'GATE-04 阻塞' }}</strong>
        <p>{{ gate04Message }}</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>资产回写候选</h2>
        <span class="tag info">{{ assets.length }} 项资产</span>
      </div>
      <div class="empty-box">
        <strong v-if="assets.length === 0">暂无资产回写记录</strong>
        <p v-else>{{ assets[0].asset_type }}：{{ assets[0].approval_status }}</p>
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
const assets = ref<any[]>([])
const publishing = ref(false)
async function load() { assets.value = await api.getAssetDispositions(props.projectId) }
async function publish() { publishing.value = true; try { await api.createAssetDisposition(props.projectId); await load() } finally { publishing.value = false } }
onMounted(load)

const gate04 = computed(() => props.gates.find(gate => gate.code === 'GATE-04'))
const gate04Message = computed(() => {
  if (!gate04.value) return '未收到后端 GATE-04 状态。'
  if (gate04.value.passed) return '可进入资产候选审批与发布。'
  return gate04.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-04 未通过。'
})
</script>
