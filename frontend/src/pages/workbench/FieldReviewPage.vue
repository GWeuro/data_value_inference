<template>
  <div class="state-section">
    <!-- Page Title -->
    <div class="page-title-row">
      <h1>字段审核</h1>
      <span class="page-code">P06</span>
      <span class="page-status">项目阶段：field_review_in_progress</span>
    </div>
    <p class="page-desc">在字段审核进行中快照下，查看已有演示字段事实并完成确认、修改、驳回或补充信息。</p>

    <!-- Ready Banner -->
    <div class="status-banner">
      <span class="banner-icon">✅</span>
      <div class="banner-text">
        <strong>字段审核进行中 — 演示数据只保留已有字段事实</strong>
        <span>本页只引用字段名、来源、用途、主标签和状态；规则/LLM 建议、置信度、冲突和 Review 明细显示为待补演示数据。</span>
      </div>
    </div>

    <!-- Summary Cards -->
    <div class="summary-grid">
      <div class="summary-card">
        <h3>已处理</h3>
        <div class="summary-number">10 <span class="num-detail">/ 13 字段</span></div>
        <div class="sub-line">确认 <strong>9</strong> · 驳回 <strong>1</strong>（resource_availability）</div>
      </div>
      <div class="summary-card">
        <h3>冲突明细</h3>
        <div class="summary-number">—</div>
        <div class="sub-line">通用演示数据未提供冲突记录</div>
      </div>
      <div class="summary-card">
        <h3>低置信队列</h3>
        <div class="summary-number">1</div>
        <div class="sub-line"><span class="warn">priority_level</span> 候选 · 置信度未提供</div>
      </div>
      <div class="summary-card">
        <h3>LLM / 规则状态</h3>
        <div class="summary-number">—</div>
        <div class="sub-line">建议明细待补演示数据</div>
      </div>
    </div>

    <!-- GATE-01 Field Part Summary -->
    <div class="gate-panel">
      <div class="gate-summary">
        <h3>GATE-01 字段部分校验</h3>
        <div class="gate-row">
          <span class="gate-item"><span class="pass">✅</span> 字段处理 10/13</span>
          <span class="gate-item"><span class="pending">⏳</span> 冲突明细未提供</span>
          <span class="gate-item"><span class="pass">✅</span> 来源已处理 11/12</span>
          <span class="gate-item"><span class="pending">⏳</span> 对象映射部分：待 P07 完成</span>
        </div>
        <div class="gate-row" style="margin-top:4px;">
          <span class="gate-item"><span class="fail">⛔</span> 整体闸门：未通过（对象映射未完成）</span>
        </div>
      </div>
      <div class="gate-actions">
        <RouterLink class="btn primary" :to="`/projects/${projectId}/objects`">检查 GATE-01</RouterLink>
      </div>
    </div>

    <!-- Filter Bar -->
    <div class="filter-bar">
      <div class="filter-group">
        <label>来源系统</label>
        <select>
          <option>全部</option>
          <option>SRC-01 核心业务系统</option>
          <option>SRC-02 事件记录系统</option>
          <option>SRC-03 处理工单系统</option>
          <option>SRC-04 结果评价系统</option>
          <option>SRC-05 资源状态数据</option>
          <option>未提供</option>
        </select>
      </div>
      <div class="filter-group">
        <label>状态</label>
        <select>
          <option>全部</option>
          <option>已确认</option>
          <option>候选</option>
          <option>部分可用</option>
          <option>缺失</option>
        </select>
      </div>
      <div class="filter-group">
        <label>主标签</label>
        <select>
          <option>全部</option>
          <option>IDENTITY</option>
          <option>TIME</option>
          <option>BEHAVIOR</option>
          <option>RISK</option>
          <option>STATUS</option>
          <option>PERFORMANCE</option>
          <option>VALUE</option>
          <option>QUALITY</option>
          <option>DECISION</option>
        </select>
      </div>
      <div class="filter-group">
        <label>置信度</label>
        <select>
          <option>全部</option>
          <option>高</option>
          <option>中</option>
          <option>低</option>
        </select>
      </div>
      <div class="filter-group">
        <label>冲突</label>
        <select>
          <option>全部</option>
          <option>有冲突</option>
          <option>无冲突</option>
        </select>
      </div>
      <div class="filter-group">
        <label>生成来源</label>
        <select>
          <option>全部</option>
          <option>规则</option>
          <option>LLM</option>
          <option>人工</option>
        </select>
      </div>
      <div class="filter-actions">
        <button class="btn sm" type="button">清除筛选</button>
        <button class="btn sm" type="button">应用筛选</button>
      </div>
    </div>

    <!-- Field Review Table -->
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th class="check-col"><input type="checkbox" @change="toggleAll"></th>
            <th>字段名</th>
            <th>来源系统</th>
            <th>描述</th>
            <th><span class="source-icon rule">●</span> 规则建议</th>
            <th><span class="source-icon ai">◇</span> LLM 建议</th>
            <th>主标签</th>
            <th>辅助标签</th>
            <th>置信度</th>
            <th>冲突</th>
            <th>审核状态</th>
            <th>生成来源</th>
            <th>更新时间</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="subject_id"></td>
            <td><span class="field-name">subject_id</span></td>
            <td>SRC-01</td>
            <td>识别业务主体</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">IDENTITY</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="event_id"></td>
            <td><span class="field-name">event_id</span></td>
            <td>SRC-02</td>
            <td>识别业务事件</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">IDENTITY</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="event_time"></td>
            <td><span class="field-name">event_time</span></td>
            <td>SRC-02</td>
            <td>事件发生时间</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">TIME</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="event_type"></td>
            <td><span class="field-name">event_type</span></td>
            <td>SRC-02</td>
            <td>事件类型</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">BEHAVIOR</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr class="row-candidate">
            <td class="check-col"><input type="checkbox" v-model="selected" value="priority_level"></td>
            <td><span class="field-name">priority_level</span></td>
            <td>SRC-02</td>
            <td>当前优先级</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag candidate">RISK</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag candidate">候选</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="status_code"></td>
            <td><span class="field-name">status_code</span></td>
            <td>SRC-01</td>
            <td>当前状态</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">STATUS</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="action_type"></td>
            <td><span class="field-name">action_type</span></td>
            <td>SRC-03</td>
            <td>处理动作</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">BEHAVIOR</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="action_result"></td>
            <td><span class="field-name">action_result</span></td>
            <td>SRC-03</td>
            <td>处理结果</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">PERFORMANCE</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="processing_duration"></td>
            <td><span class="field-name">processing_duration</span></td>
            <td>SRC-03</td>
            <td>闭环时长</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">PERFORMANCE</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="cost_amount"></td>
            <td><span class="field-name">cost_amount</span></td>
            <td>SRC-03</td>
            <td>处理成本</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">VALUE</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr>
            <td class="check-col"><input type="checkbox" v-model="selected" value="feedback_score"></td>
            <td><span class="field-name">feedback_score</span></td>
            <td>SRC-04</td>
            <td>结果评价</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag confirmed">QUALITY</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr class="row-partial">
            <td class="check-col"><input type="checkbox" v-model="selected" value="resource_availability"></td>
            <td><span class="field-name">resource_availability</span></td>
            <td>SRC-05</td>
            <td>当前可用资源</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag partial">STATUS</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag partial">部分可用</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
          <tr class="row-missing">
            <td class="check-col"><input type="checkbox" v-model="selected" value="root_cause_code"></td>
            <td><span class="field-name">root_cause_code</span></td>
            <td>未提供</td>
            <td>事件根因</td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="cell-label">待补演示数据</span></td>
            <td><span class="tag missing">DECISION</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="tag missing">缺失</span></td>
            <td><span class="cell-label">未提供</span></td>
            <td><span class="cell-label">待补</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Batch Bar -->
    <div class="batch-bar" :class="{ show: selected.length > 0 }">
      <span>已选择 <span class="batch-count">{{ selected.length }}</span> 个字段</span>
      <select v-model="batchAction">
        <option value="confirm">批量确认</option>
        <option value="reject">批量驳回</option>
        <option value="edit">批量修改标签</option>
      </select>
      <button class="btn primary sm" type="button" @click="showBulkPreview = true">预览批量操作</button>
      <span class="spacer"></span>
      <button class="btn sm" type="button" @click="clearSelection">清除选择</button>
    </div>

    <!-- Bulk Preview -->
    <div class="bulk-preview" :class="{ show: showBulkPreview }">
      <h3>批量操作预览</h3>
      <div class="preview-grid">
        <div class="preview-col">
          <h4>目标动作</h4>
          <p style="font-weight:600;font-size:13px;">{{ actionName }}</p>
          <h4 style="margin-top:10px;">可执行项</h4>
          <ul>
            <li v-for="field in candidates" :key="field">{{ field }}</li>
            <li v-if="candidates.length === 0" style="color:var(--muted);">未选中候选字段</li>
          </ul>
        </div>
        <div class="preview-col">
          <h4>跳过项</h4>
          <ul>
            <li class="skipped">已确认字段 — 无需处理</li>
            <li class="skipped">部分可用 / 缺失 — 需逐项处理</li>
          </ul>
          <h4 style="margin-top:10px;">影响</h4>
          <p style="font-size:12px;color:var(--muted);">确认后将写入独立、不可变 Review（共享 batch_id），业务对象映射和下游将引用本批次结果。</p>
        </div>
      </div>
      <div class="reason-field">
        <label>统一理由 <span style="color:var(--danger);">* 必填</span></label>
        <textarea placeholder="请输入批量审核理由，此理由将作为该批次所有字段 Review 的共享理由。"></textarea>
      </div>
      <div class="preview-actions">
        <button class="btn primary" type="button" @click="showBulkPreview = false; clearSelection()">确认提交</button>
        <button class="btn" type="button" @click="showBulkPreview = false">取消</button>
      </div>
    </div>

    <!-- Evidence Panel (collapsible) -->
    <div class="collapsible">
      <div class="collapsible-header" :class="{ open: isEvidenceOpen }" @click="isEvidenceOpen = !isEvidenceOpen">
        <span class="arrow">▶</span>
        <h3>选中字段依据</h3>
        <span class="hint">规则命中 · LLM 候选 · 来源识别 · 冲突说明</span>
      </div>
      <div class="collapsible-body" :class="{ open: isEvidenceOpen }">
        <div class="evidence-grid">
          <div class="evidence-card">
            <h4>● 规则命中和版本</h4>
            <p>请选中一个字段查看规则命中详情。</p>
            <p class="mono">规则版本、输入版本和命中依据由 Domain Core 返回。</p>
          </div>
          <div class="evidence-card">
            <h4>◇ AI / LLM 候选</h4>
            <p>请选中一个字段查看 AI 辅助建议详情。</p>
            <p class="mono">Prompt 版本、模型、Schema 校验结果由 LLMRun 返回。</p>
          </div>
          <div class="evidence-card">
            <h4>来源识别</h4>
            <p>请选中一个字段查看来源匹配信息。</p>
            <p class="mono">SRC-001 匹配结果、别名、版本号由 RuleRun 返回。</p>
          </div>
          <div class="evidence-card">
            <h4>冲突说明</h4>
            <p>请选中一个字段查看冲突详情。</p>
            <p class="mono">冲突类型、双方依据、裁决要求由 Domain Core 返回。</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Review History (collapsible) -->
    <div class="collapsible">
      <div class="collapsible-header" :class="{ open: isReviewOpen }" @click="isReviewOpen = !isReviewOpen">
        <span class="arrow">▶</span>
        <h3>选中字段审核历史</h3>
        <span class="hint">版本 · 动作 · 审核人 · 时间 · 理由 · batch_id</span>
      </div>
      <div class="collapsible-body" :class="{ open: isReviewOpen }">
        <div class="review-placeholder">
          <strong>暂无可展示的审核记录明细</strong><br>
          通用演示数据协议未提供 Review 记录。每个人工审核动作（confirm / edit / reject / request_more_info）将生成不可变 Review，批量动作共享 batch_id。
        </div>
      </div>
    </div>

    <!-- Bottom Actions -->
    <div class="bottom-actions">
      <button class="btn" type="button">运行/重新运行建议</button>
      <button class="btn" type="button">请求补充信息</button>
      <span class="spacer"></span>
      <RouterLink class="btn" :to="`/projects/${projectId}/import`">返回 P05</RouterLink>
      <RouterLink class="btn primary" :to="`/projects/${projectId}/objects`">检查 GATE-01</RouterLink>
    </div>

    <!-- Footer -->
    <div class="footer-note">
      <span>本页仅展示字段标签审核；GATE-01 整体通过需要 P07 完成对象映射。</span>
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
import { ref, computed } from 'vue'

const props = defineProps<{
  projectId: string
}>()

const selected = ref<string[]>([])
const allFields = [
  'subject_id', 'event_id', 'event_time', 'event_type', 'priority_level',
  'status_code', 'action_type', 'action_result', 'processing_duration',
  'cost_amount', 'feedback_score', 'resource_availability', 'root_cause_code'
]

const toggleAll = (e: any) => {
  if (e.target.checked) {
    selected.value = [...allFields]
  } else {
    selected.value = []
  }
}
const clearSelection = () => {
  selected.value = []
}

const batchAction = ref('confirm')
const showBulkPreview = ref(false)

const actionName = computed(() => {
  if (batchAction.value === 'confirm') return '批量确认'
  if (batchAction.value === 'reject') return '批量驳回'
  return '批量修改标签'
})

const candidates = computed(() => {
  return selected.value.filter(v => v === 'priority_level')
})

const isEvidenceOpen = ref(false)
const isReviewOpen = ref(false)
</script>

<style scoped>
.state-section {
  padding-bottom: 42px;
}

.page-title-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 4px;
}
.page-title-row h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: var(--text);
}
.page-title-row .page-code {
  color: var(--soft);
  font-family: var(--mono);
  font-size: 11px;
}
.page-title-row .page-status {
  margin-left: auto;
  font-size: 12px;
  color: var(--muted);
}

.page-desc {
  margin: 2px 0 18px;
  color: var(--muted);
  font-size: 13px;
}

/* ===== Status Banner ===== */
.status-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  margin-bottom: 18px;
  border-radius: var(--radius);
  background: var(--success-soft);
  border: 1px solid #c8ddd0;
}
.status-banner .banner-icon { font-size: 16px; }
.status-banner .banner-text { flex: 1; }
.status-banner .banner-text strong { display: block; }
.status-banner .banner-text span { color: var(--muted); font-size: 12px; }

/* ===== Summary Cards ===== */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 18px;
}
.summary-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 14px 16px;
  box-shadow: var(--shadow);
}
.summary-card h3 {
  margin: 0 0 6px;
  font-size: 12px;
  font-weight: 600;
  color: var(--muted);
}
.summary-number {
  font-size: 22px;
  font-weight: 700;
  color: var(--text);
}
.summary-number .num-detail {
  font-size: 13px;
  font-weight: 400;
  color: var(--muted);
}
.summary-card .sub-line {
  margin-top: 4px;
  font-size: 12px;
  color: var(--muted);
}
.summary-card .sub-line .ok { color: var(--success); }
.summary-card .sub-line .warn { color: var(--warning); }

/* ===== Gate Panel ===== */
.gate-panel {
  display: flex;
  gap: 18px;
  align-items: flex-start;
  padding: 16px 20px;
  margin-bottom: 20px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.gate-summary { flex: 1; }
.gate-summary h3 {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 700;
}
.gate-row {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
  margin-bottom: 6px;
  font-size: 12px;
}
.gate-row .gate-item { display: flex; align-items: center; gap: 5px; }
.gate-row .gate-item .pass { color: var(--success); }
.gate-row .gate-item .fail { color: var(--danger); }
.gate-row .gate-item .pending { color: var(--warning); }
.gate-actions { display: flex; gap: 8px; align-items: center; }

/* ===== Filter Bar ===== */
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  padding: 14px 16px;
  margin-bottom: 16px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  align-items: center;
}
.filter-group {
  display: flex;
  align-items: center;
  gap: 4px;
}
.filter-group label {
  font-size: 11px;
  color: var(--muted);
  white-space: nowrap;
}
.filter-group select {
  min-height: 28px;
  padding: 2px 6px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--surface);
  color: var(--text);
  font-size: 12px;
}
.filter-actions {
  margin-left: auto;
  display: flex;
  gap: 6px;
}

/* ===== Table ===== */
.table-wrap {
  overflow-x: auto;
  margin-bottom: 16px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.table-wrap table {
  width: 100%;
  min-width: 1100px;
  border-collapse: collapse;
  font-size: 12px;
  white-space: nowrap;
}
.table-wrap thead {
  background: var(--surface-subtle);
  border-bottom: 1px solid var(--line-strong);
}
.table-wrap thead th {
  padding: 8px 8px;
  text-align: left;
  font-weight: 600;
  font-size: 11px;
  color: var(--muted);
  border-right: 1px solid var(--line);
  white-space: nowrap;
}
.table-wrap thead th:last-child { border-right: none; }
.table-wrap tbody td {
  padding: 7px 8px;
  border-bottom: 1px solid var(--line);
  border-right: 1px solid #eef1f4;
  vertical-align: middle;
}
.table-wrap tbody td:last-child { border-right: none; }

.row-candidate { background: #f7f6f0; } /* candidate-bg */
.row-partial { background: var(--warning-soft); }
.row-missing { background: var(--danger-soft); }

.cell-label { color: var(--soft); font-size: 11px; }
.field-name { font-family: var(--mono); font-size: 12px; }

.tag {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 500;
}
.tag.confirmed { background: var(--success-soft); color: var(--success); border: 1px solid #c8ddd0; }
.tag.candidate { background: var(--warning-soft); color: var(--warning); border: 1px solid #ddd5be; }
.tag.partial { background: #f0f0f0; color: #7a6a3a; border: 1px solid #d5d0c0; }
.tag.missing { background: var(--danger-soft); color: var(--danger); border: 1px solid #ddc5c5; }

.source-icon {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 11px;
}
.source-icon.rule { color: var(--accent); }
.source-icon.ai { color: #5c4a69; }

.check-col { width: 30px; text-align: center; }
.check-col input { margin: 0; }

/* ===== Batch Bar ===== */
.batch-bar {
  display: none;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  margin-bottom: 16px;
  background: var(--accent-soft);
  border: 1px solid #b8cbd8;
  border-radius: var(--radius);
}
.batch-bar.show { display: flex; }
.batch-bar .batch-count { font-weight: 600; color: var(--accent); }
.batch-bar select { min-height: 28px; padding: 2px 6px; border: 1px solid var(--line); border-radius: 3px; }
.batch-bar .spacer { flex: 1; }

/* ===== Bulk Preview ===== */
.bulk-preview {
  display: none;
  padding: 16px 20px;
  margin-bottom: 16px;
  background: var(--surface);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.bulk-preview.show { display: block; }
.bulk-preview h3 { margin: 0 0 12px; font-size: 14px; }
.bulk-preview .preview-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 14px;
}
.bulk-preview .preview-col h4 {
  margin: 0 0 6px;
  font-size: 12px;
  color: var(--muted);
}
.bulk-preview .preview-col ul {
  margin: 0;
  padding-left: 18px;
  font-size: 12px;
}
.bulk-preview .preview-col ul li { margin-bottom: 3px; }
.bulk-preview .preview-col ul li.skipped { color: var(--muted); text-decoration: line-through; }
.bulk-preview .reason-field {
  margin-bottom: 12px;
}
.bulk-preview .reason-field label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 4px;
}
.bulk-preview .reason-field textarea {
  width: 100%;
  min-height: 50px;
  padding: 6px 8px;
  border: 1px solid var(--line);
  border-radius: 3px;
  font-family: inherit;
  font-size: 12px;
}
.bulk-preview .preview-actions {
  display: flex;
  gap: 8px;
}

/* ===== Collapsible ===== */
.collapsible {
  margin-bottom: 14px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.collapsible-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  cursor: pointer;
  user-select: none;
}
.collapsible-header:hover { background: var(--surface-subtle); }
.collapsible-header .arrow {
  transition: transform 0.15s;
  font-size: 10px;
  color: var(--soft);
}
.collapsible-header.open .arrow { transform: rotate(90deg); }
.collapsible-header h3 { margin: 0; font-size: 13px; flex: 1; }
.collapsible-header .hint { color: var(--soft); font-size: 11px; }
.collapsible-body {
  display: none;
  padding: 0 16px 14px;
}
.collapsible-body.open { display: block; }

.evidence-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.evidence-card {
  padding: 10px 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.evidence-card h4 {
  margin: 0 0 5px;
  font-size: 12px;
  color: var(--muted);
  font-weight: 600;
}
.evidence-card p { margin: 0; font-size: 12px; color: var(--text); }
.evidence-card .mono { font-family: var(--mono); font-size: 11px; color: var(--muted); }

.review-placeholder {
  padding: 20px;
  text-align: center;
  color: var(--muted);
  font-size: 13px;
}

/* ===== Bottom Actions ===== */
.bottom-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 16px 0;
  margin-top: 4px;
  align-items: center;
  border-top: 1px solid var(--line);
}
.bottom-actions .spacer { flex: 1; }

/* ===== Footer ===== */
.footer-note {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 24px;
  padding: 12px 0;
  color: var(--soft);
  font-size: 11px;
  border-top: 1px solid var(--line);
}
.footer-note .legend {
  display: flex;
  gap: 10px;
}

@media (max-width: 1300px) {
  .summary-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>