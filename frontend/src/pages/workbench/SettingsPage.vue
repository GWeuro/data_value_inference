<template>
  <div class="page-grid">
    <Card title="系统设置" muted="P15 环境与规则只读检查">
      <div class="table-wrap">
        <table>
          <thead><tr><th>项目</th><th>状态</th></tr></thead>
          <tbody>
            <tr><td>认证接口</td><td>已接入</td></tr>
            <tr><td>Jobs 接口</td><td>已接入</td></tr>
            <tr><td>Review 写入</td><td>占位接口</td></tr>
            <tr><td>Project/Gate 模型</td><td>待接入</td></tr>
            <tr><td>LLM 降级演示</td><td>{{ llmMode }}</td></tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="演示控制" muted="用于验收降级状态">
      <button class="secondary-action" @click="emit('run-inference')">切换 LLM 状态</button>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { inject } from 'vue'
import Card from '../../components/Card.vue'
const emit = defineEmits<{ (e: 'run-inference'): void }>()
const llmMode = inject('llmMode') as any
</script>