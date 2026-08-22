<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>系统设置</h1>
        <p>配置读取、规则版本管理和 Provider 健康检查 API 尚未接入；本页不展示伪造在线状态或配置值。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn primary" :to="`/projects/${projectId}/overview`">返回项目详情首页</RouterLink>
        <RouterLink class="btn" to="/projects">返回项目列表</RouterLink>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>配置状态</h2>
        <span class="tag warning">API 未接入</span>
      </div>
      <div class="empty-box">
        <strong>暂无真实配置接口</strong>
        <p>LLM Provider、规则版本、模板版本和环境健康状态必须来自后端受控接口；前端不会展示密钥、环境变量值或假状态。</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const projectId = computed(() => String(route.params.id))
</script>
