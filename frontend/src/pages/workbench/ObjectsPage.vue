<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">P07 · GATE-01（对象部分）</div>
        <h1>业务对象映射</h1>
        <p>确认字段与业务对象、属性、关系和来源系统的映射，完成 GATE-01 的对象部分。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/field-review`">返回 P06</RouterLink>
      </div>
    </div>

    <!-- 对象覆盖与冲突摘要 -->
    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>对象覆盖与冲突摘要</strong>
        <div class="status-bar" style="margin-top:6px">
          <div class="status-item"><span class="dot green"></span> 已确认对象 <b>3</b></div>
          <div class="status-item"><span class="dot yellow"></span> 候选对象 <b>3</b></div>
          <div class="status-item"><span class="dot red"></span> 映射冲突 <b>2</b></div>
          <div class="status-item"><span class="dot gray"></span> 未处理重复 <b>1</b></div>
          <div class="status-item"><span class="dot gray"></span> 支撑字段覆盖率 <b>83%</b></div>
        </div>
      </div>
    </div>

    <!-- 主操作按钮栏 -->
    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px">
      <button class="btn primary" type="button">生成对象候选</button>
      <button class="btn" type="button">新建候选对象</button>
      <button class="btn" type="button">确认映射</button>
      <button class="btn" type="button">驳回映射</button>
      <button class="btn" type="button">合并对象候选</button>
      <button class="btn" type="button">请求补充信息</button>
      <button class="btn danger" type="button">检查 GATE-01</button>
    </div>

    <!-- 两列布局：左侧对象列表 + 右侧详情 -->
    <div class="p07-layout">
      <!-- 左侧：对象列表 -->
      <div class="p07-left-col">
        <div class="card" style="padding:12px 14px">
          <div class="section-head" style="margin-bottom:8px">
            <h2 style="margin:0;font-size:15px;">业务对象列表</h2>
            <span class="tag info">6 个对象</span>
          </div>

          <div class="object-list-item" :class="{ active: selectedObj === '业务主体' }" @click="selectedObj = '业务主体'">
            <span class="obj-icon candidate"></span>
            <span class="obj-label">业务主体</span>
            <span class="obj-meta">3 字段 · 2 来源</span>
          </div>
          <div class="object-list-item" :class="{ active: selectedObj === '业务事件' }" @click="selectedObj = '业务事件'">
            <span class="obj-icon candidate"></span>
            <span class="obj-label">业务事件</span>
            <span class="obj-meta">4 字段 · 1 来源</span>
          </div>
          <div class="object-list-item" :class="{ active: selectedObj === '处理动作' }" @click="selectedObj = '处理动作'">
            <span class="obj-icon confirmed"></span>
            <span class="obj-label">处理动作</span>
            <span class="obj-meta">3 字段 · 1 来源</span>
          </div>
          <div class="object-list-item" :class="{ active: selectedObj === '资源状态' }" @click="selectedObj = '资源状态'">
            <span class="obj-icon conflict"></span>
            <span class="obj-label">资源状态</span>
            <span class="obj-meta">1 字段 · 1 来源</span>
          </div>
          <div class="object-list-item" :class="{ active: selectedObj === '结果评价' }" @click="selectedObj = '结果评价'">
            <span class="obj-icon confirmed"></span>
            <span class="obj-label">结果评价</span>
            <span class="obj-meta">1 字段 · 1 来源</span>
          </div>
          <div class="object-list-item" :class="{ active: selectedObj === '处理资源' }" @click="selectedObj = '处理资源'">
            <span class="obj-icon candidate"></span>
            <span class="obj-label">处理资源</span>
            <span class="obj-meta">1 字段 · 1 来源</span>
          </div>

          <div style="margin-top:8px;padding:8px 10px;background:var(--surface-subtle);border:1px dashed var(--line);border-radius:var(--radius);font-size:11px;color:var(--muted);text-align:center">
            共 6 个对象 · 3 候选 / 2 已确认 / 1 冲突
          </div>
        </div>
      </div>

      <!-- 右侧：对象详情面板 -->
      <div class="p07-right-col" v-if="selectedObj === '业务主体'">
        <!-- 选中对象详情 (业务主体) -->
        <div class="card">
          <div class="card-header">
            <h2 style="font-size:15px;">业务主体</h2>
            <span class="tag draft">候选，待审核</span>
          </div>

          <div class="form-row" style="margin-bottom:10px">
            <div class="form-group">
              <label>对象名称</label>
              <input type="text" value="业务主体" disabled>
            </div>
            <div class="form-group">
              <label>对象类型</label>
              <select disabled>
                <option selected>业务主体 (Business Subject)</option>
                <option>业务事件 (Business Event)</option>
                <option>处理动作 (Processing Action)</option>
                <option>资源状态 (Resource State)</option>
                <option>结果评价 (Outcome Evaluation)</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>业务定义</label>
            <textarea rows="2" disabled style="min-height:40px;font-size:12px;font-family:inherit;width:100%;">核心业务运转中涉及的参与主体，如客户、供应商、内部组织单元。</textarea>
          </div>
        </div>

        <!-- 支撑字段映射表 -->
        <div class="card">
          <div class="card-header">
            <h2 style="font-size:15px;margin:0;">支撑字段映射</h2>
            <span class="tag info">3 个字段</span>
          </div>
          <div style="overflow-x:auto;">
            <table>
              <thead>
                <tr><th>字段</th><th>属性</th><th>来源系统</th><th>标签</th><th>映射状态</th><th>置信度</th></tr>
              </thead>
              <tbody>
                <tr>
                  <td><code>subject_id</code></td><td>主体标识</td><td>SRC-01 核心业务系统</td><td><span class="tag confirmed">主标识</span></td>
                  <td><span class="tag confirmed">已确认</span></td><td>98%</td>
                </tr>
                <tr>
                  <td><code>status_code</code></td><td>主体状态</td><td>SRC-01 核心业务系统</td><td><span class="tag">属性</span></td>
                  <td><span class="tag draft">候选</span></td><td>85%</td>
                </tr>
                <tr>
                  <td><code>priority_level</code></td><td>主体优先级</td><td>SRC-02 事件记录系统</td><td><span class="tag warning">待确认</span></td>
                  <td><span class="tag draft">候选</span></td><td>72%</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div style="margin-top:8px;display:flex;gap:6px">
            <button class="btn sm" type="button">添加字段映射</button>
            <button class="btn sm" type="button">重新生成映射建议</button>
          </div>
        </div>

        <!-- 关系区域 -->
        <div class="card">
          <div class="card-header">
            <h2 style="font-size:15px;margin:0;">对象关系</h2>
            <span class="tag info">3 个关系</span>
          </div>
          <div class="relation-row">
            <span class="rel-type">关联</span>
            <b>业务主体</b> ← <code>subject_id</code> → <b>业务事件</b>
            <span style="margin-left:auto;color:var(--muted);font-size:11px">1:N</span>
          </div>
          <div class="relation-row">
            <span class="rel-type">触发</span>
            <b>业务事件</b> ← <code>event_id</code> → <b>处理动作</b>
            <span style="margin-left:auto;color:var(--muted);font-size:11px">1:N</span>
          </div>
          <div class="relation-row">
            <span class="rel-type">引用</span>
            <b>处理动作</b> ← <code>resource_availability</code> → <b>资源状态</b>
            <span style="margin-left:auto;color:var(--muted);font-size:11px">N:1</span>
          </div>
          <div style="margin-top:8px">
            <button class="btn sm" type="button">添加关系</button>
          </div>
        </div>

        <!-- 审核历史 -->
        <div class="fold">
          <div class="fold-header" @click="isReviewOpen = !isReviewOpen">
            <span>审核历史</span>
            <span style="margin-left:auto;color:var(--muted)">待补演示数据</span>
          </div>
          <div class="fold-body" v-show="isReviewOpen">
            <div class="empty-box" style="padding:20px;text-align:center;color:var(--muted);font-size:13px;">
              <strong>暂无可展示的 Review 明细</strong>
              <p style="margin-top:4px;">通用演示数据未提供对象映射审核人、动作、理由和时间；不补造 LLMRun 或 Review 记录。</p>
            </div>
          </div>
        </div>
      </div><!-- /right col -->

      <!-- 其他对象暂未实现详情界面，提供占位 -->
      <div class="p07-right-col" v-else>
        <div class="card" style="padding:40px 20px;text-align:center;color:var(--muted);">
          <h2>{{ selectedObj }}</h2>
          <p>请选择“业务主体”以查看完整的原型详情面板。</p>
        </div>
      </div>
    </div><!-- /p07-layout -->

  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{
  projectId: string
}>()

const selectedObj = ref('业务主体')
const isReviewOpen = ref(false)
</script>

<style scoped>
.state-section {
  padding-bottom: 42px;
}

.page-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 20px; margin-bottom: 14px; }
.eyebrow { margin-bottom: 3px; color: var(--accent); font-size: 11px; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; }
h1 { margin-bottom: 5px; font-size: 24px; line-height: 1.25; margin-top: 0; }
p { margin-bottom: 0; color: var(--muted); margin-top: 0; }
.actions { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; }

.alert {
  display: flex; align-items: flex-start; gap: 10px; padding: 10px 14px; margin-bottom: 14px;
  border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle);
}
.alert.info { background: var(--accent-soft); border-color: var(--accent-soft); }
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; color: var(--accent); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }

.status-bar { display: flex; gap: 20px; flex-wrap: wrap; padding: 6px 0; }
.status-item { display: flex; align-items: center; gap: 5px; font-size: 12px; }
.status-item .dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.status-item .dot.green { background: var(--success); }
.status-item .dot.yellow { background: var(--warning); }
.status-item .dot.red { background: var(--danger); }
.status-item .dot.gray { background: var(--soft); }

.card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow);
}
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }

.tag {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px;
  font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line);
}
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: var(--warning-soft); }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: var(--success-soft); }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: var(--accent-soft); }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: var(--warning-soft); }

table { width: 100%; border-collapse: collapse; font-size: 12px; white-space: nowrap; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
tr:hover td { background: var(--surface-subtle); }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
input, select, textarea { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box; }

.fold { margin-bottom: 10px; }
.fold-header { display: flex; align-items: center; gap: 6px; padding: 8px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); cursor: pointer; font-size: 12px; font-weight: 700; user-select: none; }
.fold-header:hover { background: var(--line); }
.fold-body { padding: 12px; border: 1px solid var(--line); border-top: none; border-radius: 0 0 var(--radius) var(--radius); }

.p07-layout { display: grid; grid-template-columns: 320px 1fr; gap: 14px; align-items: start; }
.p07-left-col { min-width: 0; }
.p07-right-col { min-width: 0; }

.object-list-item {
  display: grid; grid-template-columns: auto 1fr auto; gap: 8px; align-items: center;
  padding: 9px 10px; margin-bottom: 3px;
  border: 1px solid var(--line); border-radius: var(--radius); cursor: pointer;
}
.object-list-item:hover { background: var(--surface-subtle); }
.object-list-item.active { background: var(--accent-soft); border-color: #b8cbd8; }
.object-list-item .obj-icon { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); flex: 0 0 auto; }
.object-list-item .obj-icon.confirmed { background: var(--success); }
.object-list-item .obj-icon.conflict { background: var(--danger); }
.object-list-item .obj-icon.candidate { background: var(--warning); }
.object-list-item .obj-label { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 600; font-size: 12px; }
.object-list-item .obj-meta { color: var(--soft); font-size: 11px; white-space: nowrap; }

.relation-row { display: flex; align-items: center; gap: 6px; padding: 5px 0; font-size: 12px; }
.relation-row .rel-type { padding: 1px 5px; border: 1px solid var(--line); border-radius: 3px; font-size: 10px; color: var(--muted); background: var(--surface-subtle); }

code {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--text);
  background: var(--surface-subtle);
  padding: 2px 4px;
  border-radius: 3px;
  border: 1px solid var(--line);
}

@media (max-width: 1000px) {
  .p07-layout { grid-template-columns: 1fr; }
}
</style>