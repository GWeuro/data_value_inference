<template>
  <div class="state-section">
    <div class="page-title-row">
      <h1>字段审核</h1>
      <span class="page-status">字段数：{{ fields.length }}</span>
    </div>
    <p class="page-desc">查看当前项目字段事实，批量操作必须先预览影响，再为每个字段写入独立 Review。</p>

    <div class="summary-grid">
      <div class="summary-card">
        <h3>已确认</h3>
        <div class="summary-number">{{ confirmedCount }} <span class="num-detail">/ {{ fields.length }}</span></div>
        <div class="sub-line">来自接口字段状态，不补造审核结果</div>
      </div>
      <div class="summary-card">
        <h3>待审核</h3>
        <div class="summary-number">{{ pendingCount }}</div>
        <div class="sub-line">候选、部分可用、缺失均需人工处理</div>
      </div>
      <div class="summary-card">
        <h3>低置信/冲突</h3>
        <div class="summary-number">—</div>
        <div class="sub-line">当前 API 未返回置信度与冲突明细</div>
      </div>
      <div class="summary-card">
        <h3>批次预览</h3>
        <div class="summary-number">{{ selected.length }}</div>
        <div class="sub-line">提交时共享 batch_id</div>
      </div>
    </div>

    <div class="gate-panel">
      <div class="gate-summary">
        <h3>GATE-01 字段部分校验</h3>
        <div class="gate-row">
          <span class="gate-item"><span :class="confirmedCount === fields.length && fields.length ? 'pass' : 'pending'">●</span> 字段确认 {{ confirmedCount }}/{{ fields.length }}</span>
          <span class="gate-item"><span class="pending">●</span> 对象映射仍由业务对象映射与 GATE API 判定</span>
        </div>
      </div>
      <div class="gate-actions">
        <RouterLink class="btn primary" :to="`/projects/${projectId}/overview#gates`">查看 GATE-01</RouterLink>
      </div>
    </div>

    <div v-if="fields.length === 0" class="card" style="text-align:center;padding:36px">
      <strong>暂无字段</strong>
      <p style="margin-top:6px;color:var(--muted)">请先完成字段导入或创建项目 raw_input。</p>
      <RouterLink class="btn primary" :to="`/projects/${projectId}/import`">前往字段导入</RouterLink>
    </div>

    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th class="check-col"><input type="checkbox" :checked="allSelected" @change="toggleAll"></th>
            <th>字段名</th>
            <th>来源</th>
            <th>描述/用途</th>
            <th>主标签</th>
            <th>审核状态</th>
            <th>生成来源</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="field in fields" :key="field.name">
            <td class="check-col">
              <input type="checkbox" v-model="selected" :value="field.name">
            </td>
            <td><span class="field-name">{{ field.name }}</span></td>
            <td>{{ field.source || '-' }}</td>
            <td>{{ field.use || '-' }}</td>
            <td><span class="tag candidate">{{ field.tag || '未标注' }}</span></td>
            <td><span class="tag" :class="statusClass(field.status)">{{ statusLabel(field.status) }}</span></td>
            <td><span class="cell-label">规则/LLM 明细待接口返回</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="batch-bar" :class="{ show: selected.length > 0 }">
      <span>已选择 <span class="batch-count">{{ selected.length }}</span> 个字段</span>
      <select v-model="batchAction">
        <option value="confirm">批量确认</option>
        <option value="reject">批量驳回</option>
        <option value="request_more_info">请求补充信息</option>
      </select>
      <button class="btn primary sm" type="button" @click="showBulkPreview = true">预览批量操作</button>
      <span class="spacer"></span>
      <button class="btn sm" type="button" @click="clearSelection">清除选择</button>
    </div>

    <div class="bulk-preview" :class="{ show: showBulkPreview }">
      <h3>批量操作预览</h3>
      <div class="preview-grid">
        <div class="preview-col">
          <h4>目标动作</h4>
          <p style="font-weight:600;font-size:13px;">{{ actionName }}</p>
          <h4 style="margin-top:10px;">可执行项</h4>
          <ul>
            <li v-for="field in selected" :key="field">{{ field }}</li>
          </ul>
        </div>
        <div class="preview-col">
          <h4>影响</h4>
          <p style="font-size:12px;color:var(--muted);">提交后为每个字段写入不可变 Review，并共享 batch_id。页面不会把未提交预览显示成已确认结论。</p>
        </div>
      </div>
      <div class="reason-field">
        <label>统一理由</label>
        <textarea v-model="comment" placeholder="请输入批量审核理由。"></textarea>
      </div>
      <div v-if="submitError" class="alert danger" style="margin-top:10px">{{ submitError }}</div>
      <div class="preview-actions">
        <button class="btn primary" type="button" :disabled="submitting" @click="submitBatch">{{ submitting ? '提交中...' : '确认提交' }}</button>
        <button class="btn" type="button" @click="showBulkPreview = false">取消</button>
      </div>
    </div>

    <div class="footer-note">
      <span>字段审核只展示字段标签审核；GATE-01 整体通过仍以项目详情首页和 GATE API 为准。</span>
      <div class="legend">
        <span class="tag confirmed">已确认</span>
        <span class="tag candidate">候选，待人工审核</span>
        <span class="tag partial">部分可用</span>
        <span class="tag missing">缺失</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { api } from '../../services/api'
import type { Field } from '../../types'

const props = defineProps<{
  projectId: string
  fields: Field[]
}>()

const emit = defineEmits(['refresh-data'])

const selected = ref<string[]>([])
const batchAction = ref('confirm')
const showBulkPreview = ref(false)
const comment = ref('')
const submitting = ref(false)
const submitError = ref('')

const confirmedCount = computed(() => props.fields.filter(field => statusKey(field.status) === 'confirmed').length)
const pendingCount = computed(() => Math.max(props.fields.length - confirmedCount.value, 0))
const allSelected = computed(() => props.fields.length > 0 && selected.value.length === props.fields.length)

const actionName = computed(() => {
  if (batchAction.value === 'confirm') return '批量确认'
  if (batchAction.value === 'reject') return '批量驳回'
  return '请求补充信息'
})

function statusKey(status: string) {
  if (status === '已确认' || status === 'confirmed') return 'confirmed'
  if (status === '部分可用' || status === 'partial') return 'partial'
  if (status === '缺失' || status === 'missing') return 'missing'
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
  if (key === 'partial') return 'partial'
  if (key === 'missing') return 'missing'
  return 'candidate'
}

function toggleAll(event: Event) {
  const checked = (event.target as HTMLInputElement).checked
  selected.value = checked ? props.fields.map(field => field.name) : []
}

function clearSelection() {
  selected.value = []
}

async function submitBatch() {
  submitting.value = true
  submitError.value = ''
  try {
    await api.batchReviewFields(props.projectId, {
      action: batchAction.value,
      field_names: selected.value,
      batch_id: `field-${Date.now()}`,
      comment: comment.value,
      reviewer_role: localStorage.getItem('workbench_role') || '产品/知识工程师'
    })
    showBulkPreview.value = false
    clearSelection()
    emit('refresh-data')
  } catch (err) {
    submitError.value = err instanceof Error ? err.message : '批量审核提交失败'
  } finally {
    submitting.value = false
  }
}
</script>
