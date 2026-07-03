<template>
  <div class="page-grid">
    <Card title="机会卡片列表" muted="P08 仅已确认卡片进入后续页面">
      <div v-if="loading" class="empty-state">加载中...</div>
      <div v-else class="card-list">
        <div v-for="item in filteredOpportunities" :key="item.id" class="opportunity-card">
          <div class="panel-head">
            <div>
              <h3><input type="checkbox" :value="item.id" v-model="selected" /> {{ item.title }}</h3>
              <p>{{ item.issue }}</p>
            </div>
            <span :class="['status-pill', item.status === 'confirmed' ? 'success' : 'warning']">{{ item.status }}</span>
          </div>
          <p>{{ item.action }}</p>
          <div class="pill-list">
            <span v-for="field in item.fields" :key="field" class="status-pill">{{ field }}</span>
          </div>
          <RouterLink class="secondary-action" :to="`/projects/${projectContext?.id}/opportunity-detail`" style="margin-top: 1rem; display: inline-block;">查看详情 (P09)</RouterLink>
        </div>
      </div>
      <div class="action-row" style="margin-top: 1rem;">
        <button class="primary-action" :disabled="loading" @click="generate">生成机会卡片</button>
        <button class="success-action" :disabled="selected.length === 0" @click="batchReview('confirm')">批量确认 ({{ selected.length }})</button>
        <button class="danger-action" :disabled="selected.length === 0" @click="batchReview('reject')">批量驳回 ({{ selected.length }})</button>
      </div>
    </Card>
    <Card title="数量门槛" muted="standard 模式需确认 3-5 张卡片">
      <p>已确认：{{ confirmedCount }}</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject, ref, computed, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'
import type { JobDetail } from '../../types'

const props = defineProps<{ job: JobDetail | null, runningInference: boolean, businessRole: boolean }>()
const emit = defineEmits<{ (e: 'run-inference'): void }>()
const projectContext = inject('projectContext') as any
const opportunities = ref<any[]>([])
const loading = ref(false)
const selected = ref<string[]>([])

const filteredOpportunities = computed(() => {
  return opportunities.value.filter(item => !props.businessRole || item.status === 'confirmed')
})
const confirmedCount = computed(() => opportunities.value.filter(item => item.status === 'confirmed').length)

async function loadData() {
  if (!projectContext.value?.id) return
  loading.value = true
  try {
    opportunities.value = await api.getOpportunities(projectContext.value)
  } finally {
    loading.value = false
  }
}

async function generate() {
  if (!projectContext.value?.id) return
  loading.value = true
  try {
    await api.generateOpportunities(projectContext.value.id)
    await loadData()
  } catch (err) {
    alert('生成失败: ' + String(err))
  } finally {
    loading.value = false
  }
}

async function batchReview(action: 'confirm' | 'reject') {
  if (!projectContext.value?.id) return
  try {
    await api.batchReviewOpportunities(projectContext.value.id, {
      action,
      ids: selected.value
    })
    alert('批量操作成功')
    selected.value = []
    await loadData()
  } catch (err) {
    alert('批量操作失败: ' + String(err))
  }
}

onMounted(loadData)
</script>