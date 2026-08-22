<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>机会卡片详情</h1>
        <p>展示当前项目真实机会卡片详情；无卡片时保持空态，不补造示例结论。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/opportunities`">返回机会卡片列表</RouterLink>
      </div>
    </div>

    <div v-if="loading" class="card">
      <div class="empty-box">正在加载机会卡片...</div>
    </div>

    <div v-else-if="error" class="card">
      <div class="alert danger">{{ error }}</div>
    </div>

    <div v-else-if="!card" class="card">
      <div class="empty-box">
        <strong>暂无机会卡片</strong>
        <p>请先在机会卡片列表生成候选卡片。</p>
      </div>
    </div>

    <template v-else>
      <section class="section">
        <div class="section-head">
          <div>
            <h2>{{ card.title }}</h2>
            <p>{{ card.issue || '未提供业务问题描述' }}</p>
          </div>
          <span class="tag" :class="statusClass(card.status)">{{ statusLabel(card.status) }}</span>
        </div>
        <div class="section-body">
          <div class="kpi-grid">
            <div class="score-box"><span>业务动作</span><strong>{{ card.action || '-' }}</strong></div>
            <div class="score-box"><span>目标 KPI</span><strong>{{ card.kpi || '-' }}</strong></div>
            <div class="score-box"><span>价值类型</span><strong>{{ card.valueType || '-' }}</strong></div>
            <div class="score-box"><span>置信度</span><strong>{{ card.confidence ?? '-' }}</strong></div>
          </div>
        </div>
      </section>

      <section class="section">
        <div class="section-head">
          <div>
            <h2>字段与缺口引用</h2>
            <p>客户报告只能引用已确认且版本有效的对象。</p>
          </div>
        </div>
        <div class="section-body">
          <div class="field-grid">
            <div class="readonly-field">
              <label>引用字段</label>
              <p>{{ card.fields?.length ? card.fields.join('、') : '无字段引用' }}</p>
            </div>
            <div class="readonly-field">
              <label>数据缺口</label>
              <p>{{ card.dataGaps?.length ? card.dataGaps.join('、') : '无缺口记录' }}</p>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../../services/api'
import type { Opportunity } from '../../types'

const props = defineProps<{
  projectId: string
  opportunities: Opportunity[]
}>()

const route = useRoute()
const loadedCard = ref<Opportunity | null>(null)
const loading = ref(false)
const error = ref('')
const opportunityId = computed(() => String(route.params.opportunityId || ''))
const card = computed(() => loadedCard.value || props.opportunities.find(item => item.id === opportunityId.value) || null)

async function loadCard() {
  if (!opportunityId.value) {
    loadedCard.value = null
    return
  }
  loading.value = true
  error.value = ''
  try {
    loadedCard.value = await api.getOpportunity(props.projectId, opportunityId.value)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '机会卡片详情加载失败'
  } finally {
    loading.value = false
  }
}

function statusKey(status: string) {
  if (status === 'confirmed' || status === '已确认') return 'confirmed'
  if (status === 'rejected' || status === '已驳回') return 'rejected'
  return 'candidate'
}

function statusLabel(status: string) {
  const key = statusKey(status)
  if (key === 'confirmed') return '已确认'
  if (key === 'rejected') return '已驳回'
  return '候选'
}

function statusClass(status: string) {
  const key = statusKey(status)
  if (key === 'confirmed') return 'confirmed'
  if (key === 'rejected') return 'warning'
  return 'mono'
}

watch(opportunityId, loadCard)
onMounted(loadCard)
</script>
