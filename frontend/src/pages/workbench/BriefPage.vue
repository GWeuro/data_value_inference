<template>
  <div class="page-grid">
    <Card title="业务简报" muted="定义项目目标和业务流程">
      <form class="form-grid" @submit.prevent="saveBrief">
        <label>
          <span>业务目标</span>
          <textarea v-model="brief.goal" rows="2" required :disabled="loading"></textarea>
        </label>
        <label>
          <span>目标 KPI</span>
          <input v-model="brief.target_kpi" :disabled="loading" />
        </label>
        <label>
          <span>当前判断流程</span>
          <textarea v-model="brief.current_decision_process" rows="3" :disabled="loading"></textarea>
        </label>
        <div class="split-row">
          <label>
            <span>判断频次</span>
            <input v-model="brief.decision_frequency" :disabled="loading" />
          </label>
          <label>
            <span>错误或低效代价</span>
            <input v-model="brief.cost_of_error" :disabled="loading" />
          </label>
        </div>
        
        <div class="gate-actions" style="margin-top: 1rem">
          <button type="submit" class="primary-action" :disabled="loading">保存简报</button>
          <span style="flex: 1"></span>
          <span class="status-pill">{{ brief.review_status }}</span>
          <button type="button" class="success-action" @click="review('confirm')" :disabled="loading">确认</button>
          <button type="button" class="danger-action" @click="review('reject')" :disabled="loading">驳回</button>
        </div>
      </form>
    </Card>
    
    <Card title="数据来源" muted="尚未接通后端，展示本地演示">
      <div class="table-wrap">
        <table>
          <thead><tr><th>来源代码</th><th>来源名称</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="row in dataSources" :key="row.code">
              <td>{{ row.code }}</td><td>{{ row.name }}</td><td>{{ row.status }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
  </div>
</template>

<script setup lang="ts">
import { inject, ref, onMounted } from 'vue'
import Card from '../../components/Card.vue'
import { api } from '../../services/api'
import { dataSources } from '../../data/demoProject'

const context = inject('projectContext') as any
const brief = ref<any>({})
const loading = ref(false)

async function loadBrief() {
  if (!context.value?.id) return
  loading.value = true
  try {
    brief.value = await api.getBrief(context.value.id)
  } catch (err) {
    console.error('Failed to load brief', err)
  } finally {
    loading.value = false
  }
}

async function saveBrief() {
  if (!context.value?.id) return
  loading.value = true
  try {
    brief.value = await api.updateBrief(context.value.id, brief.value)
    alert('保存成功')
  } catch (err) {
    alert('保存失败: ' + String(err))
  } finally {
    loading.value = false
  }
}

async function review(action: string) {
  if (!context.value?.id) return
  loading.value = true
  try {
    await api.createReview({
      target_type: 'summary',
      target_id: context.value.id,
      action: action,
      after_json: brief.value
    })
    brief.value.review_status = action === 'confirm' ? 'confirmed' : 'rejected'
    await saveBrief()
  } catch (err) {
    alert('审核操作失败: ' + String(err))
  } finally {
    loading.value = false
  }
}

onMounted(loadBrief)
</script>