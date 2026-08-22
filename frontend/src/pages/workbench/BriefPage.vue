<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>业务简报</h1>
        <p>录入和确认最小业务上下文；保存和审核均调用后端 API。</p>
      </div>
      <div class="actions">
        <button class="btn" type="button" :disabled="loading" @click="loadBrief">刷新</button>
        <button class="btn" type="button" :disabled="saving" @click="saveBrief">{{ saving ? '保存中...' : '保存' }}</button>
        <button class="btn primary" type="button" :disabled="reviewing" @click="confirmBrief">{{ reviewing ? '确认中...' : '确认简报' }}</button>
      </div>
    </div>

    <div v-if="error" class="alert danger">{{ error }}</div>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>业务上下文</h2>
          <p>未确认内容不得进入报告；确认动作会写入统一 Review。</p>
        </div>
        <span class="tag" :class="reviewStatus === 'confirmed' ? 'confirmed' : 'draft'">{{ reviewStatus || 'draft' }}</span>
      </div>
      <div class="section-body">
        <div class="form-grid">
          <div class="form-field span-2">
            <label for="goal">业务目标</label>
            <input id="goal" v-model="form.goal">
          </div>
          <div class="form-field span-2">
            <label for="target-kpi">目标 KPI</label>
            <input id="target-kpi" v-model="form.target_kpi">
          </div>
          <div class="form-field span-3">
            <label for="process">当前决策流程</label>
            <textarea id="process" v-model="form.current_decision_process"></textarea>
          </div>
          <div class="form-field">
            <label for="frequency">判断频次</label>
            <input id="frequency" v-model="form.decision_frequency">
          </div>
          <div class="form-field span-3">
            <label for="cost">错误或低效代价</label>
            <textarea id="cost" v-model="form.cost_of_error"></textarea>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { api } from '../../services/api'

const props = defineProps<{
  projectId: string
}>()

const emit = defineEmits(['refresh-data'])

const form = reactive({
  goal: '',
  target_kpi: '',
  current_decision_process: '',
  decision_frequency: '',
  cost_of_error: ''
})
const reviewStatus = ref('')
const briefId = ref('')
const loading = ref(false)
const saving = ref(false)
const reviewing = ref(false)
const error = ref('')

async function loadBrief() {
  loading.value = true
  error.value = ''
  try {
    const brief = await api.getBrief(props.projectId)
    form.goal = brief.goal || ''
    form.target_kpi = brief.target_kpi || ''
    form.current_decision_process = brief.current_decision_process || ''
    form.decision_frequency = brief.decision_frequency || ''
    form.cost_of_error = brief.cost_of_error || ''
    reviewStatus.value = brief.review_status || ''
    briefId.value = brief.id || ''
  } catch (err) {
    error.value = err instanceof Error ? err.message : '业务简报加载失败'
  } finally {
    loading.value = false
  }
}

async function saveBrief() {
  saving.value = true
  error.value = ''
  try {
    const brief = await api.updateBrief(props.projectId, form)
    reviewStatus.value = brief.review_status || reviewStatus.value
    emit('refresh-data')
  } catch (err) {
    error.value = err instanceof Error ? err.message : '业务简报保存失败'
    throw err
  } finally {
    saving.value = false
  }
}

async function confirmBrief() {
  reviewing.value = true
  error.value = ''
  try {
    await saveBrief()
    if (!briefId.value) throw new Error('业务简报 ID 不存在，无法提交 Review')
    await api.createReview({
      project_id: props.projectId,
      target_type: 'business_brief',
      target_id: briefId.value,
      action: 'confirm',
      after_json: { review_status: 'confirmed' },
      comment: '确认业务简报',
      reviewer_role: localStorage.getItem('workbench_role') || '产品/知识工程师'
    })
    reviewStatus.value = 'confirmed'
    emit('refresh-data')
  } catch (err) {
    error.value = err instanceof Error ? err.message : '业务简报确认失败'
  } finally {
    reviewing.value = false
  }
}

onMounted(loadBrief)
</script>
