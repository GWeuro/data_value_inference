<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>字段导入</h1>
        <p>当前阶段沿用项目创建时的 raw_input 解析结果；本页展示后端字段接口返回的真实字段。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/brief`">返回业务简报</RouterLink>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/field-review`">进入字段审核</RouterLink>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>导入批次</h2>
        <span class="tag info">{{ fields.length }} 个字段</span>
      </div>
      <div class="empty-box" v-if="fields.length === 0">
        <strong>暂无字段</strong>
        <p>请在创建项目时填写 raw_input，或后续接入独立字段导入 API。</p>
      </div>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>字段名</th>
              <th>来源</th>
              <th>描述/用途</th>
              <th>标签</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="field in fields" :key="field.name">
              <td><code>{{ field.name }}</code></td>
              <td>{{ field.source || '-' }}</td>
              <td>{{ field.use || '-' }}</td>
              <td>{{ field.tag || '未标注' }}</td>
              <td><span class="tag" :class="statusClass(field.status)">{{ statusLabel(field.status) }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Field } from '../../types'

defineProps<{
  projectId: string
  fields: Field[]
}>()

function statusKey(status: string) {
  if (status === 'confirmed' || status === '已确认') return 'confirmed'
  if (status === 'partial' || status === '部分可用') return 'partial'
  if (status === 'missing' || status === '缺失') return 'missing'
  return 'candidate'
}

function statusLabel(status: string) {
  const key = statusKey(status)
  if (key === 'confirmed') return '已确认'
  if (key === 'partial') return '部分可用'
  if (key === 'missing') return '缺失'
  return '候选'
}

function statusClass(status: string) {
  const key = statusKey(status)
  if (key === 'confirmed') return 'confirmed'
  if (key === 'partial') return 'warning'
  if (key === 'missing') return 'failed'
  return 'info'
}
</script>
