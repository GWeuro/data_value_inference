<template>
  <main class="page-shell">
    <header class="topbar">
      <div>
        <p class="eyebrow">P02 创建项目页</p>
        <h1>创建诊断任务</h1>
      </div>
      <RouterLink class="ghost-action" to="/projects">返回项目列表</RouterLink>
    </header>

    <section class="content-grid two">
      <form class="panel form-grid" @submit.prevent="submit">
        <label>
          <span>项目/任务名称</span>
          <input v-model.trim="name" required maxlength="100" placeholder="如：核心业务运营效率诊断" />
        </label>
        <label>
          <span>字段或系统清单</span>
          <textarea v-model.trim="rawInput" required rows="10" placeholder="event_id, event_time, priority_level, action_result"></textarea>
        </label>
        <label>
          <span>业务目标</span>
          <input v-model.trim="goalsInput" placeholder="缩短闭环时长, 降低重复处理比例" />
        </label>
        <p v-if="error" class="error-text">{{ error }}</p>
        <button class="primary-action" :disabled="loading">{{ loading ? '创建中...' : '创建并进入字段导入' }}</button>
      </form>

      <aside class="panel">
        <h2>创建规则</h2>
        <p>首版创建的是后端 `jobs` 任务，并映射为诊断项目上下文。完整 Project/Gate 模型后续再接入。</p>
        <div class="fact-list">
          <span>输入必须包含字段或系统清单</span>
          <span>业务目标用于约束推理方向</span>
          <span>创建后可在 P05/P06 运行真实推理</span>
        </div>
      </aside>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../services/api'

const router = useRouter()
const name = ref('核心业务运营效率诊断')
const rawInput = ref('subject_id, event_id, event_time, event_type, priority_level, status_code, action_type, action_result, processing_duration, cost_amount, feedback_score, resource_availability')
const goalsInput = ref('缩短高优先级业务事件的闭环时长')
const loading = ref(false)
const error = ref('')

async function submit() {
  loading.value = true
  error.value = ''
  try {
    const goals = goalsInput.value.split(/[\n,;；，、]/).map((item) => item.trim()).filter(Boolean)
    const response = await api.createProject({ 
      name: name.value, 
      client_name: '测试客户',
      industry: '金融',
      delivery_mode: 'standard',
      raw_input: rawInput.value, 
      goals 
    })
    router.push(`/projects/${response.id}/import`)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '创建失败'
  } finally {
    loading.value = false
  }
}
</script>
