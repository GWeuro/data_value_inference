<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <h1>机会卡片列表页</h1>
        <p>生成、筛选和汇总业务机会卡片，GATE-02 结果以真实确认数量与后端 GATE API 为准。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/overview`">返回项目详情首页</RouterLink>
      </div>
    </div>

    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>交付模式与数量门槛</strong>
        <p>当前为 <b>{{ context.deliveryMode || 'standard' }}</b> 模式，已确认 <b>{{ confirmedCount }}</b> 张机会卡片。{{ gateMessage }}</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>1. 生成控制区</h2>
        <span class="tag info">规则候选 + LLM 候选</span>
      </div>
      <div class="form-row">
        <div class="form-group" style="min-width:120px;flex:0">
          <label>生成范围</label>
          <select disabled>
            <option>全部业务对象</option>
          </select>
        </div>
        <div class="form-group" style="min-width:120px;flex:0">
          <label>启用 LLM</label>
          <select disabled>
            <option>按后端配置</option>
          </select>
        </div>
      </div>
      <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn primary" type="button" :disabled="generating" @click="generateCards">{{ generating ? '生成中...' : '生成候选卡片' }}</button>
        <span v-if="actionError" class="tag draft">{{ actionError }}</span>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>2. 卡片摘要表</h2>
        <span class="tag" :class="gate02?.passed ? 'confirmed' : 'draft'">{{ confirmedCount }} 已确认 / {{ candidateCount }} 候选或其他</span>
      </div>
      <div v-if="opportunities.length === 0" class="empty-box">
        <strong>暂无机会卡片</strong>
        <p>请先生成候选卡片。生成结果仍为候选，必须人工 Review 后才进入报告基线。</p>
      </div>
      <div v-else style="max-height:420px;overflow-y:auto;border:1px solid var(--line);border-radius:var(--radius)">
        <table>
          <thead>
            <tr>
              <th style="width:32px"><label class="checkbox-label"><input type="checkbox" :checked="allSelected" @change="toggleAll"></label></th>
              <th style="min-width:160px">卡片标题</th>
              <th>业务动作</th>
              <th>目标 KPI</th>
              <th>字段数</th>
              <th>缺口</th>
              <th>审核状态</th>
              <th>来源/置信度</th>
              <th style="width:50px"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in opportunities" :key="item.id || item.title">
              <td><label class="checkbox-label"><input type="checkbox" v-model="selected" :value="item.id || item.title" :disabled="!item.id"></label></td>
              <td><b>{{ item.title }}</b><br><span style="font-size:11px;color:var(--muted)">{{ item.issue || '-' }}</span></td>
              <td>{{ item.action || '-' }}</td>
              <td>{{ item.kpi || '-' }}</td>
              <td>{{ item.fields?.length || 0 }}</td>
              <td>{{ item.dataGaps?.length || 0 }}</td>
              <td><span class="tag" :class="statusClass(item.status)">{{ statusLabel(item.status) }}</span></td>
              <td><span style="font-size:11px;color:var(--muted)">{{ item.confidence ?? '-' }}</span></td>
              <td><RouterLink class="btn link sm" :to="detailPath(item)">详情</RouterLink></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card" style="border:2px solid var(--accent);background:var(--accent-soft)">
      <div class="card-header">
        <h2>3. 批量审核区</h2>
        <span class="tag info">已选 {{ selected.length }} 张</span>
      </div>
      <div class="alert info" style="margin-bottom:10px">
        <div class="alert-body">
          <p style="margin:0;font-size:12px;color:var(--muted)">批量操作会为每个机会卡片生成独立 Review，并共享 batch_id。已确认卡片不会自动进入客户报告，报告准入仍需后续 GATE。</p>
        </div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <select v-model="batchAction" style="max-width:140px">
          <option value="confirm">批量确认</option>
          <option value="reject">批量驳回</option>
        </select>
        <button class="btn primary" type="button" :disabled="selected.length === 0" @click="showPreview = true">预览批量操作</button>
        <button class="btn" type="button" @click="clearSelection">清除</button>
        <RouterLink class="btn" :to="`/projects/${projectId}/overview#gates`">检查 GATE-02</RouterLink>
      </div>
    </div>

    <div class="bulk-preview" :class="{ show: showPreview }">
      <h3>机会卡片批量操作预览</h3>
      <div class="preview-grid">
        <div class="preview-col">
          <h4>目标动作</h4>
          <p style="font-weight:600;font-size:13px;">{{ batchAction === 'confirm' ? '批量确认' : '批量驳回' }}</p>
          <h4 style="margin-top:10px;">卡片 ID</h4>
          <ul>
            <li v-for="id in selected" :key="id">{{ id }}</li>
          </ul>
        </div>
        <div class="preview-col">
          <h4>影响</h4>
          <p style="font-size:12px;color:var(--muted);">提交后更新卡片 review_status，写入 Review 和 OperationAudit。GATE-02 需要刷新后由后端重新判定。</p>
        </div>
      </div>
      <div class="reason-field">
        <label>统一理由</label>
        <textarea v-model="comment" placeholder="请输入批量审核理由。"></textarea>
      </div>
      <div v-if="actionError" class="alert danger" style="margin-top:10px">{{ actionError }}</div>
      <div class="preview-actions">
        <button class="btn primary" type="button" :disabled="submitting" @click="submitBatch">{{ submitting ? '提交中...' : '确认提交' }}</button>
        <button class="btn" type="button" @click="showPreview = false">取消</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { api } from '../../services/api'
import type { GateStatus, Opportunity } from '../../types'

const props = defineProps<{
  projectId: string
  context: any
  opportunities: Opportunity[]
  gates: GateStatus[]
}>()

const emit = defineEmits(['refresh-data'])

const selected = ref<string[]>([])
const batchAction = ref('confirm')
const comment = ref('')
const showPreview = ref(false)
const generating = ref(false)
const submitting = ref(false)
const actionError = ref('')

const confirmedCount = computed(() => props.opportunities.filter(item => statusKey(item.status) === 'confirmed').length)
const candidateCount = computed(() => Math.max(props.opportunities.length - confirmedCount.value, 0))
const allSelected = computed(() => props.opportunities.length > 0 && selected.value.length === props.opportunities.filter(item => item.id).length)
const gate02 = computed(() => props.gates.find(gate => gate.code === 'GATE-02'))
const gateMessage = computed(() => {
  if (!gate02.value) return 'GATE-02 状态尚未返回。'
  if (gate02.value.passed) return 'GATE-02 已通过。'
  return gate02.value.blockers.map(blocker => blocker.message).join('；') || 'GATE-02 未通过。'
})

function statusKey(status: string) {
  if (status === '已确认' || status === 'confirmed') return 'confirmed'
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
  if (key === 'rejected') return 'draft'
  return 'candidate'
}

function toggleAll(event: Event) {
  const checked = (event.target as HTMLInputElement).checked
  selected.value = checked ? props.opportunities.map(item => item.id).filter(Boolean) as string[] : []
}

function clearSelection() {
  selected.value = []
}

function detailPath(item: Opportunity) {
  return item.id
    ? `/projects/${props.projectId}/opportunity-detail/${item.id}`
    : `/projects/${props.projectId}/opportunity-detail`
}

async function generateCards() {
  generating.value = true
  actionError.value = ''
  try {
    await api.generateOpportunities(props.projectId)
    emit('refresh-data')
  } catch (err) {
    actionError.value = err instanceof Error ? err.message : '候选卡片生成失败'
  } finally {
    generating.value = false
  }
}

async function submitBatch() {
  submitting.value = true
  actionError.value = ''
  try {
    await api.batchReviewOpportunities(props.projectId, {
      action: batchAction.value,
      ids: selected.value,
      batch_id: `opportunity-${Date.now()}`,
      comment: comment.value,
      reviewer_role: localStorage.getItem('workbench_role') || '产品/知识工程师'
    })
    showPreview.value = false
    clearSelection()
    emit('refresh-data')
  } catch (err) {
    actionError.value = err instanceof Error ? err.message : '批量审核提交失败'
  } finally {
    submitting.value = false
  }
}
</script>
