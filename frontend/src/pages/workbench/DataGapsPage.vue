<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>数据缺口页</h1>
        <p>对已确认机会卡片反推字段需求，当前列表来自后端数据缺口 API。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/opportunities`">返回机会卡片列表</RouterLink>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/valuation`">进入价值估算</RouterLink>
      </div>
    </div>

    <div class="alert" :class="gate02?.passed ? 'success' : 'info'">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>{{ gate02?.passed ? 'GATE-02 已通过' : 'GATE-02 尚未通过或未返回' }}</strong>
        <p>{{ gate02Message }}</p>
      </div>
    </div>

    <div class="summary-grid">
      <div class="summary-card"><div class="value">{{ gaps.length }}</div><div class="label">字段需求总数</div></div>
      <div class="summary-card"><div class="value" style="color:var(--success)">{{ availableCount }}</div><div class="label">已满足</div></div>
      <div class="summary-card"><div class="value" style="color:var(--warning)">{{ partialCount }}</div><div class="label">部分满足</div></div>
      <div class="summary-card"><div class="value" style="color:var(--danger)">{{ missingCount }}</div><div class="label">缺失</div></div>
      <div class="summary-card"><div class="value">{{ readiness }}%</div><div class="label">数据就绪度</div></div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>字段需求缺口表</h2>
        <div style="display:flex;gap:6px;align-items:center">
          <span class="tag info">{{ gaps.length }} 个字段需求</span>
          <button class="btn sm" type="button" :disabled="loading" @click="loadGaps">刷新</button>
        </div>
      </div>
      <div v-if="loading" class="empty-box">正在加载数据缺口...</div>
      <div v-else-if="error" class="alert danger">{{ error }}</div>
      <div v-else-if="gaps.length === 0" class="empty-box">
        <strong>暂无数据缺口</strong>
        <p>当前后端没有返回字段需求缺口。</p>
      </div>
      <div v-else style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>字段需求</th>
              <th>重要性</th>
              <th>当前状态</th>
              <th>获取建议</th>
              <th>审核提示</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="gap in gaps" :key="gap.id">
              <td><b>{{ gap.need }}</b></td>
              <td>{{ gap.importance || '-' }}</td>
              <td><span class="tag" :class="gapClass(gap.status)">{{ gap.status || '候选' }}</span></td>
              <td>{{ gap.suggestion || '-' }}</td>
              <td>确认或修改缺口状态需在后续 Review API 中逐项落库。</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../../services/api'
import type { GateStatus } from '../../types'

interface DataGap {
  id: string
  need: string
  importance: string
  status: string
  suggestion: string
}

const props = defineProps<{
  projectId: string
  gates: GateStatus[]
}>()

const gaps = ref<DataGap[]>([])
const loading = ref(false)
const error = ref('')

const gate02 = computed(() => props.gates.find(gate => gate.code === 'GATE-02'))
const gate02Message = computed(() => {
  if (!gate02.value) return '未收到后端 GATE-02 状态，页面仅允许查看。'
  if (gate02.value.passed) return '已具备数据缺口分析条件。'
  return gate02.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-02 未通过。'
})

const availableCount = computed(() => gaps.value.filter(gap => normalizedStatus(gap.status) === 'available').length)
const partialCount = computed(() => gaps.value.filter(gap => normalizedStatus(gap.status) === 'partial').length)
const missingCount = computed(() => gaps.value.filter(gap => normalizedStatus(gap.status) === 'missing').length)
const readiness = computed(() => gaps.value.length === 0 ? 0 : Math.round((availableCount.value / gaps.value.length) * 100))

function normalizedStatus(status: string) {
  if (status === 'available' || status === '已满足') return 'available'
  if (status === 'partial' || status === '部分可用' || status === '部分满足') return 'partial'
  if (status === 'missing' || status === '缺失') return 'missing'
  return 'candidate'
}

function gapClass(status: string) {
  const key = normalizedStatus(status)
  if (key === 'available') return 'available'
  if (key === 'partial') return 'partial'
  if (key === 'missing') return 'missing'
  return 'draft'
}

async function loadGaps() {
  loading.value = true
  error.value = ''
  try {
    gaps.value = await api.getDataGaps(props.projectId)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '数据缺口加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadGaps)
</script>
