<template>
  <div class="state-section">
    <!-- 页面头部 -->
    <div class="page-head">
      <div>
        <div class="eyebrow">P10</div>
        <h1>数据缺口页</h1>
        <p>对已确认机会卡片反推字段需求，审核已有、部分和缺失状态，形成数据补充方案。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/opportunities`">返回 P08</RouterLink>
        <RouterLink class="btn primary" :to="`/projects/${projectId}/valuation`">进入 P11</RouterLink>
      </div>
    </div>

    <!-- 前置条件 -->
    <div class="alert success">
      <div class="alert-icon">&#10003;</div>
      <div class="alert-body">
        <strong>GATE-02 已通过</strong>
        <p>当前项目已有 5 张已确认机会卡片，已具备数据缺口分析条件。缺口分析结果将影响价值估算。</p>
      </div>
    </div>

    <!-- 卡片选择与缺口摘要 -->
    <div class="card">
      <div class="card-header">
        <h2>卡片选择</h2>
        <span class="tag info">已确认卡片: 5</span>
      </div>
      <div class="form-row">
        <div class="form-group" style="flex:2">
          <label>目标机会卡片</label>
          <select>
            <option>全部已确认卡片（综合缺口分析）</option>
            <option>OC-001 事件响应时间优化</option>
            <option>OC-002 资源分配效率提升</option>
            <option>OC-003 根因定位速度改进</option>
            <option>OC-004 客户满意度提升</option>
            <option>OC-005 处理成本优化</option>
          </select>
          <div class="hint">选择单卡片查看其专属缺口，或选择全部查看综合缺口摘要</div>
        </div>
      </div>
    </div>

    <!-- 缺口摘要 -->
    <div class="summary-grid">
      <div class="summary-card"><div class="value">5</div><div class="label">字段需求总数</div></div>
      <div class="summary-card"><div class="value" style="color:var(--success)">3</div><div class="label">已满足 (available)</div></div>
      <div class="summary-card"><div class="value" style="color:var(--warning)">1</div><div class="label">部分满足 (partial)</div></div>
      <div class="summary-card"><div class="value" style="color:var(--danger)">1</div><div class="label">缺失 (missing)</div></div>
      <div class="summary-card"><div class="value">60%</div><div class="label" style="color:var(--warning)">数据就绪度</div></div>
    </div>

    <!-- 就绪度进度条 -->
    <div style="margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin-bottom:4px">
        <span>数据就绪度分布</span>
        <span>available=3 | partial=1 | missing=1</span>
      </div>
      <div class="progress-bar">
        <div class="fill available" style="width:60%"></div>
      </div>
      <div style="display:flex;gap:14px;margin-top:4px;font-size:11px">
        <span style="color:var(--success)">&#9679; available (3)</span>
        <span style="color:var(--warning)">&#9679; partial (1)</span>
        <span style="color:var(--danger)">&#9679; missing (1)</span>
      </div>
    </div>

    <!-- 筛选区 -->
    <div class="card">
      <div class="card-header">
        <h2>筛选区</h2>
        <span class="tag info">3 个筛选维度</span>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>来源</label>
          <select>
            <option>全部来源</option>
            <option>事件记录系统</option>
            <option>处理工单系统</option>
            <option>资源状态数据</option>
            <option>结果评价系统</option>
          </select>
        </div>
        <div class="form-group">
          <label>重要性</label>
          <select>
            <option>全部</option>
            <option>高</option>
            <option>中</option>
            <option>低</option>
          </select>
        </div>
        <div class="form-group">
          <label>缺口状态</label>
          <select>
            <option>全部状态</option>
            <option>available — 已满足</option>
            <option>partial — 部分满足</option>
            <option>missing — 缺失</option>
          </select>
        </div>
        <div class="form-group">
          <label>&nbsp;</label>
          <div style="display:flex;gap:4px">
            <button class="btn sm" type="button">筛选</button>
            <button class="btn sm" type="button">清除</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 缺口表格 -->
    <div class="card">
      <div class="card-header">
        <h2>字段需求缺口表</h2>
        <div style="display:flex;gap:6px;align-items:center">
          <span class="tag info">5 个字段需求</span>
          <button class="btn sm" type="button">&#8635; 重新生成</button>
          <button class="btn sm" type="button">+ 新增需求</button>
        </div>
      </div>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th style="width:28px"><input type="checkbox" disabled title="全选"></th>
              <th>字段需求</th>
              <th>业务含义</th>
              <th>重要性</th>
              <th>当前状态</th>
              <th>来源</th>
              <th>获取建议</th>
              <th>影响卡片数</th>
              <th>审核状态</th>
              <th>处理动作</th>
            </tr>
          </thead>
          <tbody>
            <tr class="selected">
              <td><input type="checkbox" checked></td>
              <td><b>事件类型与时间</b></td>
              <td>事件分类与时间戳</td>
              <td><span class="tag" style="background:#f5eded;color:var(--danger);border-color:#d5bebe">高</span></td>
              <td><span class="tag available">available</span></td>
              <td>事件记录系统<br><span style="color:var(--soft);font-size:11px">SRC-02</span></td>
              <td>已有数据源—利用现有字段</td>
              <td><span class="impact-badge">4</span></td>
              <td><span class="tag confirmed">已确认</span></td>
              <td><button class="btn sm">刷新</button></td>
            </tr>
            <tr>
              <td><input type="checkbox" checked></td>
              <td><b>历史处理结果</b></td>
              <td>历史操作结果记录</td>
              <td><span class="tag" style="background:#f5eded;color:var(--danger);border-color:#d5bebe">高</span></td>
              <td><span class="tag available">available</span></td>
              <td>处理工单系统<br><span style="color:var(--soft);font-size:11px">SRC-03</span></td>
              <td>已有数据源—利用现有字段</td>
              <td><span class="impact-badge">3</span></td>
              <td><span class="tag confirmed">已确认</span></td>
              <td><button class="btn sm">刷新</button></td>
            </tr>
            <tr>
              <td><input type="checkbox"></td>
              <td><b>当前资源可用性</b></td>
              <td>资源当前状态</td>
              <td><span class="tag" style="background:#f5f0e7;color:#7a6a38;border-color:#d5ccae">中</span></td>
              <td><span class="tag partial">partial</span></td>
              <td>资源状态数据<br><span style="color:var(--soft);font-size:11px">SRC-05</span></td>
              <td>补充 API 对接—人力排班</td>
              <td><span class="impact-badge">2</span></td>
              <td><span class="tag warning">待审核</span></td>
              <td><button class="btn sm">补充说明</button></td>
            </tr>
            <tr>
              <td><input type="checkbox"></td>
              <td><b>事件根因编码</b></td>
              <td>事件根因分类编码</td>
              <td><span class="tag" style="background:#f5eded;color:var(--danger);border-color:#d5bebe">高</span></td>
              <td><span class="tag missing">missing</span></td>
              <td>暂无<br><span style="color:var(--soft);font-size:11px">—</span></td>
              <td>新增数据源—根因分类库</td>
              <td><span class="impact-badge">2</span></td>
              <td><span class="tag draft">候选</span></td>
              <td><button class="btn sm primary">请求数据</button></td>
            </tr>
            <tr>
              <td><input type="checkbox" checked></td>
              <td><b>结果评价</b></td>
              <td>客户评价结果</td>
              <td><span class="tag" style="background:#f5f0e7;color:#7a6a38;border-color:#d5ccae">中</span></td>
              <td><span class="tag available">available</span></td>
              <td>结果评价系统<br><span style="color:var(--soft);font-size:11px">SRC-04</span></td>
              <td>已有数据源—利用现有字段</td>
              <td><span class="impact-badge">1</span></td>
              <td><span class="tag confirmed">已确认</span></td>
              <td><button class="btn sm">刷新</button></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;font-size:12px;color:var(--muted)">
        <span>共 5 条，每页 50 条</span>
        <div style="display:flex;gap:4px">
          <button class="btn sm" disabled>&lt;</button>
          <button class="btn sm" disabled>1</button>
          <button class="btn sm" disabled>&gt;</button>
        </div>
      </div>
    </div>

    <!-- 选中缺口详情 -->
    <div class="section-head">
      <h2>选中缺口详情</h2>
      <span class="tag info" style="font-size:11px">点击表格行切换选中</span>
    </div>
    <div class="detail-panel">
      <!-- 当前状态 -->
      <div class="detail-card">
        <h3>当前状态</h3>
        <div class="field-value">事件类型与时间</div>
        <div style="margin:6px 0"><span class="tag available">available — 已满足</span></div>
        <p><strong>来源：</strong><span>事件记录系统 (SRC-02)</span></p>
        <p><strong>业务含义：</strong><span>事件发生时间与分类标识，用于计算响应时长和分类统计</span></p>
        <p><strong>责任人：</strong><span>待补演示数据</span></p>
      </div>
      <!-- 获取建议 -->
      <div class="detail-card">
        <h3>获取建议</h3>
        <p style="margin-bottom:8px">已有数据源，无需额外获取。当前字段 event_type、event_time 已确认可用。</p>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">
          <button class="btn sm">补充字段说明</button>
          <button class="btn sm">标记处理方案</button>
        </div>
      </div>
      <!-- 影响卡片 -->
      <div class="detail-card">
        <h3>影响卡片</h3>
        <div style="display:flex;flex-direction:column;gap:6px">
          <div style="display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:var(--surface-subtle);border-radius:3px;font-size:12px">
            <span>OC-001 事件响应时间优化</span><span class="tag confirmed">已确认</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:var(--surface-subtle);border-radius:3px;font-size:12px">
            <span>OC-002 资源分配效率提升</span><span class="tag confirmed">已确认</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:var(--surface-subtle);border-radius:3px;font-size:12px">
            <span>OC-003 根因定位速度改进</span><span class="tag confirmed">已确认</span>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:var(--surface-subtle);border-radius:3px;font-size:12px">
            <span>OC-004 客户满意度提升</span><span class="tag confirmed">已确认</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 批量操作区 -->
    <div class="card" style="border:2px solid var(--accent);background:var(--accent-soft)">
      <div class="card-header">
        <h2>批量操作区</h2>
        <span class="tag info">待提交</span>
      </div>
      <div class="batch-bar">
        <span class="count">已选择 3</span>
        <span style="color:var(--muted);font-size:12px;margin-left:4px">个字段需求</span>
        <div class="actions">
          <button class="btn sm">批量确认</button>
          <button class="btn sm" style="margin-left:4px">批量修改状态</button>
          <button class="btn sm primary" style="margin-left:4px">请求补充数据</button>
        </div>
      </div>
      <div class="alert info" style="margin-bottom:0;margin-top:8px">
        <div class="alert-icon">&#9432;</div>
        <div class="alert-body">
          <p>批量操作前请确认筛选和勾选结果。提交前将展示批量操作预览，逐项确认后生成独立 Review。</p>
        </div>
      </div>
    </div>

    <!-- 关键状态区 -->
    <section style="margin-top:32px;padding-top:20px;border-top:2px solid var(--line-strong)" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">数据缺口页关键状态补全。以下状态展示在缺口解决流程中涉及的关键分支。</p>
      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态（无缺口）</a>
        <a href="#state-locked" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">前置锁定</a>
        <a href="#state-supplementing" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">数据补充中</a>
        <a href="#state-resolved" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">缺口已解决</a>
        <a href="#state-revalidation" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">需重审</a>
        <a href="#state-batch-preview" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">批量处理预览</a>
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  projectId: string
}>()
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

.alert { display: flex; align-items: flex-start; gap: 10px; padding: 10px 14px; margin-bottom: 14px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle); }
.alert.success { background: var(--success-soft); border-color: #bed5c6; }
.alert.info { background: var(--accent-soft); border-color: #b8cbd8; }
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; color: var(--success); }
.alert.info .alert-icon { color: var(--accent); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }

.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }

.tag { display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px; font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line); }
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.available { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.partial { background: #f5f0e7; color: #7a6a38; border-color: #d5ccae; }
.tag.missing { background: var(--danger-soft); color: var(--danger); border-color: #d5bebe; }

.summary-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; margin-bottom: 14px; }
.summary-card { padding: 12px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); text-align: center; }
.summary-card .value { font-size: 24px; font-weight: 700; color: var(--text); line-height: 1.2; }
.summary-card .label { font-size: 11px; color: var(--muted); margin-top: 3px; }

.progress-bar { height: 6px; background: var(--surface-strong); border-radius: 3px; overflow: hidden; }
.progress-bar .fill { height: 100%; border-radius: 3px; }
.progress-bar .fill.available { background: var(--success); }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-group .hint { color: var(--soft); font-size: 11px; margin-top: 2px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
input[type="text"], input[type="number"], select { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box;}

table { width: 100%; border-collapse: collapse; font-size: 12px; white-space: nowrap; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
tr:hover td { background: var(--surface-subtle); }
tr.selected td { background: var(--accent-soft); }

.impact-badge { display: inline-flex; align-items: center; justify-content: center; min-width: 22px; height: 22px; padding: 0 5px; background: var(--accent-soft); color: var(--accent); border-radius: 11px; font-size: 11px; font-weight: 700; }

.section-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.section-head h2 { margin: 0; font-size: 15px; }

.detail-panel { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px; margin-bottom: 14px; }
.detail-card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; }
.detail-card h3 { margin: 0 0 8px; font-size: 12px; color: var(--muted); }
.detail-card .field-value { font-size: 14px; font-weight: 700; margin-bottom: 4px; }
.detail-card p { font-size: 12px; margin: 0 0 4px; }

.batch-bar { display: flex; align-items: center; padding: 10px 14px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.batch-bar .count { font-weight: 700; font-size: 13px; }
.batch-bar .actions { margin-left: auto; }
</style>