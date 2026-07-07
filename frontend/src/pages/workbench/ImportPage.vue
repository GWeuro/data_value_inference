<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">P05</div>
        <h1>字段导入页</h1>
        <p class="page-desc">上传、解析、校验并确认 Excel/CSV 字段和系统清单，形成可追溯的导入批次、数据来源和字段对象。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn ghost" :to="`/projects/${projectId}/overview`">返回 P03</RouterLink>
      </div>
    </div>

    <!-- 前置条件与导入说明 -->
    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>导入说明</strong>
        <p>支持 Excel (.xlsx/.xls) 和 CSV 格式。字段名和来源系统为最低必需列。描述、频率和脱敏样例为可选列。样例数据需脱敏，不得包含客户真实明文信息。本页面不依赖 LLM。</p>
      </div>
    </div>

    <!-- 上传与文件设置 -->
    <div class="card">
      <div class="card-header">
        <h2>1. 上传与文件设置</h2>
        <span class="tag info">选择文件</span>
      </div>
      <div class="form-row">
        <div class="form-group" style="flex:2">
          <label>字段清单文件</label>
          <input type="file" class="file-input" disabled placeholder="[文件上传控件 — 选择 Excel 或 CSV 文件]">
          <div class="hint">支持 .xlsx, .xls, .csv；最大 20MB</div>
        </div>
        <div class="form-group">
          <label>编码</label>
          <select disabled>
            <option>UTF-8</option>
            <option>GBK</option>
            <option>GB2312</option>
          </select>
        </div>
        <div class="form-group">
          <label>工作表</label>
          <select disabled>
            <option>Sheet1</option>
          </select>
        </div>
      </div>
      <div style="margin-top:8px;display:flex;gap:8px">
        <button class="btn primary" type="button" disabled>上传并解析</button>
      </div>
    </div>

    <!-- 列映射区 -->
    <div class="card">
      <div class="card-header">
        <h2>2. 列映射区</h2>
        <span class="tag info">识别列 / 缺失列</span>
      </div>
      <table>
        <thead>
          <tr><th>映射字段</th><th>文件列</th><th>状态</th><th>说明</th></tr>
        </thead>
        <tbody>
          <tr><td><b>字段名</b> <span class="tag required">必需</span></td><td>字段名称</td><td><span class="tag confirmed">已识别</span></td><td>—</td></tr>
          <tr><td><b>来源系统</b> <span class="tag required">必需</span></td><td>所属系统</td><td><span class="tag confirmed">已识别</span></td><td>—</td></tr>
          <tr><td>描述</td><td>字段描述</td><td><span class="tag info">可选</span></td><td>—</td></tr>
          <tr><td>频率</td><td><span style="color:var(--danger)">未识别</span></td><td><span class="tag failed">缺失</span></td><td>列名不匹配，请检查或重新映射</td></tr>
          <tr><td>脱敏样例</td><td>样例数据</td><td><span class="tag info">可选</span></td><td>—</td></tr>
        </tbody>
      </table>
      <div style="margin-top:10px;display:flex;gap:8px">
        <button class="btn sm" type="button" disabled>重新映射列</button>
      </div>
    </div>

    <!-- 批次策略 -->
    <div class="card">
      <div class="card-header">
        <h2>3. 批次策略</h2>
        <span class="tag info">首次导入</span>
      </div>
      <p class="section-desc">当前尚无有效导入批次。本批次将成为项目的初始有效输入。</p>
    </div>

    <!-- 解析摘要 -->
    <div class="card">
      <div class="card-header">
        <h2>4. 解析摘要</h2>
        <span class="tag confirmed">校验通过</span>
      </div>
      <div class="summary-grid">
        <div class="summary-card"><div class="value success">12</div><div class="label">有效字段</div></div>
        <div class="summary-card"><div class="value danger">2</div><div class="label">错误行</div></div>
        <div class="summary-card"><div class="value warning">1</div><div class="label">重复组</div></div>
        <div class="summary-card"><div class="value warning">1</div><div class="label">未知来源</div></div>
        <div class="summary-card"><div class="value">85.7%</div><div class="label">导入成功率</div></div>
      </div>
      <table class="info-table">
        <tr><td class="lbl">批次 ID</td><td>待补演示数据</td><td class="lbl">状态</td><td><span class="tag info">已校验</span></td></tr>
        <tr><td class="lbl">文件</td><td>待补演示数据</td><td class="lbl">文件大小</td><td>待补演示数据</td></tr>
        <tr><td class="lbl">总字段数</td><td>14</td><td class="lbl">来源数</td><td>5</td></tr>
      </table>
    </div>

    <!-- 错误清单 -->
    <div class="card">
      <div class="card-header">
        <h2>5. 错误清单</h2>
        <span class="tag failed">2 个错误</span>
      </div>
      <table>
        <thead>
          <tr><th>行号</th><th>列名</th><th>错误类型</th><th>原值</th><th>处理建议</th></tr>
        </thead>
        <tbody>
          <tr>
            <td>6</td><td>字段名称</td><td><span class="tag failed">空值</span></td>
            <td><code class="muted-code">(空)</code></td><td>补充字段名或删除空行</td>
          </tr>
          <tr>
            <td>9</td><td>所属系统</td><td><span class="tag failed">非法字符</span></td>
            <td><code>SRC-01??</code></td><td>清理非法字符或修正来源名</td>
          </tr>
        </tbody>
      </table>
      <div style="margin-top:10px;display:flex;gap:8px">
        <button class="btn sm" type="button" disabled>下载错误清单</button>
      </div>
    </div>

    <!-- 重复组与来源问题 -->
    <div class="fold">
      <div class="fold-header" @click="isFoldOpen = !isFoldOpen">
        <span>6. 重复组与来源问题</span>
        <span class="fold-meta">1 重复组 / 1 未知来源</span>
      </div>
      <div class="fold-body" v-show="isFoldOpen">
        <h3 class="sub-heading">重复组</h3>
        <table>
          <thead>
            <tr><th>组号</th><th>标准化字段名</th><th>来源范围</th><th>原始行</th><th>差异摘要</th><th>处置动作</th></tr>
          </thead>
          <tbody>
            <tr>
              <td>1</td><td><code>event_time</code></td><td>SRC-02, SRC-03</td><td>4, 18</td>
              <td>字段名相同，来源系统不同</td>
              <td>
                <select class="sm-select">
                  <option>请选择</option>
                  <option>保留</option>
                  <option>合并</option>
                  <option>修正</option>
                  <option>驳回</option>
                </select>
              </td>
            </tr>
          </tbody>
        </table>

        <h3 class="sub-heading mt">未知来源</h3>
        <table>
          <thead>
            <tr><th>原始来源名</th><th>识别状态</th><th>候选来源</th><th>影响字段数</th><th>处理动作</th></tr>
          </thead>
          <tbody>
            <tr>
              <td><code>legacy_reports</code></td>
              <td><span class="tag warning">未识别</span></td>
              <td>—，需人工映射或创建项目内来源</td>
              <td>1</td>
              <td><span class="muted">不阻断导入，但影响 GATE-01</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 有效字段预览 -->
    <div class="card">
      <div class="card-header">
        <h2>7. 有效字段预览</h2>
        <span class="tag confirmed">12 个有效字段</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>行号</th><th>字段名</th><th>标准化字段名</th><th>来源系统</th><th>描述</th><th>频率</th><th>样例状态</th></tr>
          </thead>
          <tbody>
            <tr><td>1</td><td><code>subject_id</code></td><td><code>subject_id</code></td><td>SRC-01 核心业务系统</td><td>识别业务主体</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>2</td><td><code>event_id</code></td><td><code>event_id</code></td><td>SRC-02 事件记录系统</td><td>识别业务事件</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>3</td><td><code>event_time</code></td><td><code>event_time</code></td><td>SRC-02 事件记录系统</td><td>事件发生时间</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>4</td><td><code>event_type</code></td><td><code>event_type</code></td><td>SRC-02 事件记录系统</td><td>事件类型</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>5</td><td><code>priority_level</code></td><td><code>priority_level</code></td><td>SRC-02 事件记录系统</td><td>当前优先级</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>6</td><td><code>status_code</code></td><td><code>status_code</code></td><td>SRC-01 核心业务系统</td><td>当前状态</td><td>待补演示数据</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>7</td><td><code>action_type</code></td><td><code>action_type</code></td><td>SRC-03 处理工单系统</td><td>处理动作</td><td>事件驱动</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>8</td><td><code>action_result</code></td><td><code>action_result</code></td><td>SRC-03 处理工单系统</td><td>处理结果</td><td>事件驱动</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>9</td><td><code>processing_duration</code></td><td><code>processing_duration</code></td><td>SRC-03 处理工单系统</td><td>闭环时长</td><td>事件驱动</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>10</td><td><code>cost_amount</code></td><td><code>cost_amount</code></td><td>SRC-03 处理工单系统</td><td>处理成本</td><td>事件驱动</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>11</td><td><code>feedback_score</code></td><td><code>feedback_score</code></td><td>SRC-04 结果评价系统</td><td>结果评价</td><td>每事件</td><td><span class="tag confirmed">有</span></td></tr>
            <tr><td>12</td><td><code>resource_availability</code></td><td><code>resource_availability</code></td><td>SRC-05 资源状态数据</td><td>当前可用资源</td><td>每日</td><td><span class="tag warning">部分可用</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 批次确认区 -->
    <div class="card highlight-card">
      <div class="card-header">
        <h2>8. 批次确认区</h2>
        <span class="tag info">待确认</span>
      </div>
      <div class="alert info mb">
        <div class="alert-body">
          <p>当前批次已完成解析校验。请确认以下内容：有效字段 12 个，错误行 2 个（不进入有效字段），重复组 1 个（待处置），未知来源 1 个（不阻断导入）。批次确认后写入 Review。</p>
        </div>
      </div>
      <div class="form-group">
        <label>确认理由</label>
        <textarea rows="2" class="reason-textarea" placeholder="请输入确认理由，说明本批次的完整性和质量判断" v-model="confirmReason"></textarea>
      </div>
      <div class="btn-group">
        <RouterLink class="btn primary" :to="`/projects/${projectId}/field-review`">确认作为有效输入</RouterLink>
        <button class="btn" type="button" disabled>放弃批次</button>
        <button class="btn" type="button" disabled>重新上传</button>
      </div>
    </div>

    <!-- 历史区 -->
    <div class="fold">
      <div class="fold-header" @click="isHistoryFoldOpen = !isHistoryFoldOpen">
        <span>9. 批次历史与操作审计</span>
        <span class="fold-meta">无历史记录</span>
      </div>
      <div class="fold-body" v-show="isHistoryFoldOpen">
        <div class="alert">
          <div class="alert-body">
            <p>暂无历史导入批次。此页面为首次导入。</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{
  projectId: string
}>()

const isFoldOpen = ref(false)
const isHistoryFoldOpen = ref(false)
const confirmReason = ref('批次校验通过。有效字段 12 个，错误行不影响，重复组已标记为合并处理，未知来源影响后续 GATE-01 但不阻断导入。确认作为当前有效输入。')
</script>

<style scoped>
.state-section {
  padding-bottom: 42px;
}
.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 14px;
}
.page-desc {
  max-width: 780px;
  margin: 0;
  color: var(--muted);
}
.eyebrow {
  margin-bottom: 3px;
  color: var(--accent);
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
h1 {
  margin: 0 0 5px 0;
  font-size: 24px;
  line-height: 1.25;
}

.alert {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 14px;
  margin-bottom: 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-subtle);
}
.alert.info { background: var(--accent-soft); border-color: #b8cbd8; }
.alert-icon {
  flex: 0 0 auto;
  font-size: 15px;
  margin-top: 1px;
}
.alert-body {
  min-width: 0;
  flex: 1;
}
.alert-body strong {
  display: block;
  margin-bottom: 2px;
}
.alert-body p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
}

.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 16px 18px;
  margin-bottom: 14px;
}
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}
.card-header h2 {
  margin: 0;
  font-size: 15px;
}

.form-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.form-group {
  margin-bottom: 12px;
}
.form-group label {
  display: block;
  margin-bottom: 4px;
  font-weight: 700;
  font-size: 12px;
}
.form-group .hint {
  color: var(--soft);
  font-size: 11px;
  margin-top: 2px;
}
.file-input {
  padding: 6px;
  min-height: 34px;
  border: 1px dashed var(--line-strong);
  background: var(--surface-subtle);
  width: 100%;
}
select, input {
  width: 100%;
  min-height: 34px;
  padding: 6px 10px;
  border: 1px solid var(--line-strong);
  border-radius: var(--radius);
  font-size: 13px;
  background: var(--surface);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
th {
  padding: 8px 9px;
  color: var(--muted);
  font-weight: 700;
  font-size: 11px;
  text-align: left;
  border-bottom: 2px solid var(--line);
  white-space: nowrap;
}
td {
  padding: 7px 9px;
  border-bottom: 1px solid var(--line);
  vertical-align: top;
}
tr:hover td { background: #f9fafb; }

.tag {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px;
  font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line);
}
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.failed { background: var(--danger-soft); color: var(--danger); border-color: #d5bebe; }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.required { font-size: 10px; padding: 1px 4px; }

.section-desc {
  margin-bottom: 8px;
  margin-top: 0;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.summary-card {
  padding: 12px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  text-align: center;
}
.summary-card .value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text);
  line-height: 1.2;
}
.summary-card .value.success { color: var(--success); }
.summary-card .value.danger { color: var(--danger); }
.summary-card .value.warning { color: var(--warning); }
.summary-card .label {
  font-size: 11px;
  color: var(--muted);
  margin-top: 3px;
}

.info-table td.lbl {
  font-weight: 700;
}

.muted-code {
  color: var(--muted);
}

.fold {
  margin-bottom: 10px;
}
.fold-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  cursor: pointer;
  font-size: 12px;
  font-weight: 700;
}
.fold-header:hover { background: #eef0f3; }
.fold-meta {
  margin-left: auto;
  color: var(--muted);
}
.fold-body {
  padding: 12px;
  border: 1px solid var(--line);
  border-top: none;
  border-radius: 0 0 var(--radius) var(--radius);
}

.sub-heading {
  margin-bottom: 6px;
  margin-top: 0;
  font-size: 13px;
}
.sub-heading.mt { margin-top: 12px; }

.sm-select {
  width: auto;
  min-height: 28px;
  font-size: 11px;
}

.table-wrap {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius);
}

.highlight-card {
  border: 2px solid var(--accent);
  background: var(--accent-soft);
}
.mb { margin-bottom: 10px; }
.reason-textarea {
  width: 100%;
  min-height: 50px;
  padding: 6px 10px;
  border: 1px solid var(--line-strong);
  border-radius: var(--radius);
  font-size: 13px;
  font-family: var(--font);
}

.btn-group {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>