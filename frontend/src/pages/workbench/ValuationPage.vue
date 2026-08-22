<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>价值估算页</h1>
        <p>读取后端价值变量，按 V = A x DeltaP x F x E 展示可追溯区间；变量不足时不补造收益结论。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn sm" :to="`/projects/${projectId}/data-gaps`">返回数据缺口</RouterLink>
        <button class="btn sm" type="button" :disabled="loading" @click="loadVariables">刷新变量</button>
      </div>
    </div>

    <div class="alert" :class="gate03?.passed ? 'success' : 'info'">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>{{ gate03?.passed ? 'GATE-03 已通过' : 'GATE-03 尚未通过' }}</strong>
        <p>{{ gate03Message }}</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>1. 价值摘要</h2>
        <span class="tag" :class="valueRange ? 'confirmed' : 'draft'">{{ valueRange ? '可计算' : '变量不足' }}</span>
      </div>
      <div class="value-result">
        <div class="value-card">
          <div class="val lower">{{ valueRange ? formatMoney(valueRange.lower) : '-' }}</div>
          <div class="lbl">年价值下界</div>
        </div>
        <div class="value-card">
          <div class="val upper">{{ valueRange ? formatMoney(valueRange.upper) : '-' }}</div>
          <div class="lbl">年价值上界</div>
        </div>
        <div class="value-card">
          <div class="val formula">V = A x DeltaP x F x E</div>
          <div class="lbl">缺少任一变量时不计算客户结论</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>2. 价值变量表</h2>
        <span class="tag info">{{ variables.length }} 个变量</span>
      </div>
      <div v-if="loading" class="empty-box">正在加载价值变量...</div>
      <div v-else-if="error" class="alert danger">{{ error }}</div>
      <div v-else-if="variables.length === 0" class="empty-box">
        <strong>暂无价值变量</strong>
        <p>当前项目尚未生成价值变量。</p>
      </div>
      <div v-else class="scroll-table-wrap">
        <table>
          <thead>
            <tr>
              <th>变量</th>
              <th>来源</th>
              <th>下界</th>
              <th>上界</th>
              <th>单位</th>
              <th>审核状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in variables" :key="item.id">
              <td><b>{{ item.variable }}</b></td>
              <td>{{ item.source || '-' }}</td>
              <td>{{ item.lower }}</td>
              <td>{{ item.upper }}</td>
              <td>{{ item.unit || '-' }}</td>
              <td><span class="tag draft">待 Review API 确认</span></td>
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

interface ValuationVariable {
  id: string
  variable: string
  lower: number
  upper: number
  unit: string
  source: string
}

const props = defineProps<{
  projectId: string
  gates: GateStatus[]
}>()

const variables = ref<ValuationVariable[]>([])
const loading = ref(false)
const error = ref('')

const gate03 = computed(() => props.gates.find(gate => gate.code === 'GATE-03'))
const gate03Message = computed(() => {
  if (!gate03.value) return '未收到后端 GATE-03 状态，页面仅允许查看。'
  if (gate03.value.passed) return '价值与验证基线已满足。'
  return gate03.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-03 未通过。'
})

const selected = computed(() => ({
  A: findVariable(['A', 'AOV', '单次业务动作价值', '客单价']),
  DELTA_P: findVariable(['DELTA_P', 'ΔP', '提升幅度', '判断改善区间']),
  F: findVariable(['F', '年发生频次', '发生频次']),
  E: findVariable(['E', '可审计系数', '审计系数'])
}))

const valueRange = computed(() => {
  const vars = selected.value
  if (!vars.A || !vars.DELTA_P || !vars.F || !vars.E) return null
  return {
    lower: vars.A.lower * vars.DELTA_P.lower * vars.F.lower * vars.E.lower,
    upper: vars.A.upper * vars.DELTA_P.upper * vars.F.upper * vars.E.upper
  }
})

function findVariable(aliases: string[]) {
  return variables.value.find(item => {
    const normalized = item.variable.toUpperCase().replace('Δ', 'DELTA_')
    return aliases.some(alias => normalized.includes(alias.toUpperCase().replace('Δ', 'DELTA_')))
  })
}

function formatMoney(value: number) {
  return `¥${Math.round(value).toLocaleString('zh-CN')}`
}

async function loadVariables() {
  loading.value = true
  error.value = ''
  try {
    variables.value = await api.getValuationVariables(props.projectId)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '价值变量加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadVariables)
</script>
