<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">P08</div>
        <h1>机会卡片列表页</h1>
        <p>生成、筛选和汇总业务机会卡片，管理 GATE-02 进度。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/overview`">返回 P03</RouterLink>
      </div>
    </div>

    <!-- 交付模式与确认数量门槛 -->
    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>交付模式与数量门槛</strong>
        <p>当前为 <b>standard</b> 模式，需要确认 <b>3-5</b> 张机会卡片才可通过 GATE-02。通用演示数据仅明确 <b>1</b> 张已确认卡片，其余 4 张为候选；本页标注演示数据不完整，不补造确认数量或 Review。</p>
      </div>
    </div>

    <!-- 生成控制区 -->
    <div class="card">
      <div class="card-header">
        <h2>1. 生成控制区</h2>
        <span class="tag info">LLM 候选 + 规则候选</span>
      </div>
      <div class="form-row">
        <div class="form-group" style="min-width:120px;flex:0">
          <label>生成范围</label>
          <select>
            <option>全部业务对象</option>
            <option>仅选中对象</option>
          </select>
        </div>
        <div class="form-group" style="min-width:120px;flex:0">
          <label>行业模板版本</label>
          <select>
            <option>通用模板（版本待补）</option>
            <option>行业模板（待补演示数据）</option>
          </select>
        </div>
        <div class="form-group" style="min-width:120px;flex:0">
          <label>规则版本</label>
          <select>
            <option>已发布规则版本（待补演示数据）</option>
            <option>历史规则版本（待补演示数据）</option>
          </select>
        </div>
        <div class="form-group" style="min-width:100px;flex:0">
          <label>启用 LLM</label>
          <select>
            <option>是</option>
            <option>否</option>
          </select>
        </div>
      </div>
      <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn primary" type="button">生成候选卡片</button>
        <button class="btn" type="button">新建人工候选</button>
      </div>
    </div>

    <!-- 筛选区 -->
    <div class="card">
      <div class="card-header">
        <h2>2. 筛选区</h2>
        <span class="tag info">5 条结果</span>
      </div>
      <div class="form-row">
        <div class="form-group" style="flex:1;min-width:130px">
          <label>状态</label>
          <select>
            <option>全部</option>
            <option>候选</option>
            <option>已确认</option>
            <option>已驳回</option>
          </select>
        </div>
        <div class="form-group" style="flex:1;min-width:130px">
          <label>价值类型</label>
          <select>
            <option>全部</option>
            <option>降本</option>
            <option>增效</option>
            <option>提质</option>
            <option>风控</option>
          </select>
        </div>
        <div class="form-group" style="flex:1;min-width:130px">
          <label>目标 KPI</label>
          <select>
            <option>全部</option>
            <option>处理效率提升率</option>
            <option>风险识别覆盖率</option>
            <option>资源利用率</option>
            <option>结果评价稳定性</option>
          </select>
        </div>
        <div class="form-group" style="flex:1;min-width:130px">
          <label>生成来源</label>
          <select>
            <option>全部</option>
            <option>LLM 生成</option>
            <option>规则生成</option>
            <option>人工创建</option>
          </select>
        </div>
        <div class="form-group" style="flex:0.6;min-width:100px">
          <label>评分 ≥</label>
          <input type="number" value="0" min="0" max="10" style="min-height:34px">
        </div>
      </div>
      <div style="margin-top:8px;display:flex;gap:6px">
        <button class="btn sm" type="button">应用筛选</button>
        <button class="btn sm" type="button">清除</button>
      </div>
    </div>

    <!-- 卡片摘要表 -->
    <div class="card">
      <div class="card-header">
        <h2>3. 卡片摘要表</h2>
        <span class="tag confirmed">1 已确认 / 4 候选</span>
      </div>
      <div style="max-height:420px;overflow-y:auto;border:1px solid var(--line);border-radius:var(--radius)">
        <table>
          <thead>
            <tr>
              <th style="width:32px"><label class="checkbox-label"><input type="checkbox" disabled></label></th>
              <th style="min-width:160px">卡片标题</th>
              <th>业务动作</th>
              <th>目标 KPI</th>
              <th>责任人</th>
              <th>字段数</th>
              <th>缺口</th>
              <th title="可行性">可行</th>
              <th title="影响度">影响</th>
              <th title="紧迫性">紧迫</th>
              <th title="可验证性">可验</th>
              <th>验证状态</th>
              <th>审核状态</th>
              <th>来源</th>
              <th>更新时间</th>
              <th style="width:50px"></th>
            </tr>
          </thead>
          <tbody>
            <!-- 已确认主卡片 -->
            <tr>
              <td><label class="checkbox-label"><input type="checkbox" checked disabled></label></td>
              <td><b>优化高优先级业务事件处理顺序</b></td>
              <td>重新排序处理队列</td>
              <td>处理效率提升率</td>
              <td>运营负责人</td>
              <td>8</td>
              <td>2</td>
              <td>
                <div class="score-bar">
                  <span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span>
                  <span class="score-label">5/5</span>
                </div>
              </td>
              <td>
                <div class="score-bar">
                  <span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span>
                  <span class="score-label">4.5/5</span>
                </div>
              </td>
              <td>
                <div class="score-bar">
                  <span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span>
                  <span class="score-label">3/5</span>
                </div>
              </td>
              <td>
                <div class="score-bar">
                  <span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span>
                  <span class="score-label">4/5</span>
                </div>
              </td>
              <td><span class="tag confirmed" style="font-size:10px">已验证</span></td>
              <td><span class="tag confirmed" style="font-size:10px">已确认</span></td>
              <td><span style="font-size:11px;color:var(--muted)">未提供</span></td>
              <td><span style="font-size:11px;color:var(--muted)">待补</span></td>
              <td><RouterLink class="btn link sm" :to="`/projects/${projectId}/opportunity-detail`">详情</RouterLink></td>
            </tr>
            <!-- 候选 1 -->
            <tr>
              <td><label class="checkbox-label"><input type="checkbox"></label></td>
              <td>降低重复处理事件比例</td>
              <td>识别重复事件并合并</td>
              <td>重复处理率降低</td>
              <td>待补</td>
              <td>6</td>
              <td>3</td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-label">4/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span><span class="score-seg empty"></span><span class="score-label">3.5/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">3/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-label">4/5</span></div></td>
              <td><span class="tag draft" style="font-size:10px">待验证</span></td>
              <td><span class="tag candidate" style="font-size:10px">候选</span></td>
              <td><span style="font-size:11px;color:var(--muted)">未提供</span></td>
              <td><span style="font-size:11px;color:var(--muted)">待补</span></td>
              <td><RouterLink class="btn link sm" :to="`/projects/${projectId}/opportunity-detail`">详情</RouterLink></td>
            </tr>
            <!-- 候选 2 -->
            <tr>
              <td><label class="checkbox-label"><input type="checkbox"></label></td>
              <td>提前识别高风险业务事件</td>
              <td>构建风险预判规则</td>
              <td>风险识别覆盖率</td>
              <td>待补</td>
              <td>7</td>
              <td>1</td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span><span class="score-label">4.5/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-label">5/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span><span class="score-seg empty"></span><span class="score-label">3.5/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">3/5</span></div></td>
              <td><span class="tag draft" style="font-size:10px">待验证</span></td>
              <td><span class="tag candidate" style="font-size:10px">候选</span></td>
              <td><span style="font-size:11px;color:var(--muted)">未提供</span></td>
              <td><span style="font-size:11px;color:var(--muted)">待补</span></td>
              <td><RouterLink class="btn link sm" :to="`/projects/${projectId}/opportunity-detail`">详情</RouterLink></td>
            </tr>
            <!-- 候选 3 -->
            <tr>
              <td><label class="checkbox-label"><input type="checkbox"></label></td>
              <td>优化资源分配与处理节奏</td>
              <td>动态调配处理资源</td>
              <td>资源利用率</td>
              <td>待补</td>
              <td>5</td>
              <td>4</td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">3/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span><span class="score-seg empty"></span><span class="score-label">3.5/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">2/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-label">4/5</span></div></td>
              <td><span class="tag draft" style="font-size:10px">待验证</span></td>
              <td><span class="tag candidate" style="font-size:10px">候选</span></td>
              <td><span style="font-size:11px;color:var(--muted)">未提供</span></td>
              <td><span style="font-size:11px;color:var(--muted)">待补</span></td>
              <td><RouterLink class="btn link sm" :to="`/projects/${projectId}/opportunity-detail`">详情</RouterLink></td>
            </tr>
            <!-- 候选 4 -->
            <tr>
              <td><label class="checkbox-label"><input type="checkbox"></label></td>
              <td>提升处理结果评价稳定性</td>
              <td>优化反馈闭环机制</td>
              <td>结果评价稳定性</td>
              <td>待补</td>
              <td>4</td>
              <td>3</td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">3/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">3/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-seg empty"></span><span class="score-label">2/5</span></div></td>
              <td><div class="score-bar"><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg filled"></span><span class="score-seg half"></span><span class="score-seg empty"></span><span class="score-label">3.5/5</span></div></td>
              <td><span class="tag draft" style="font-size:10px">待验证</span></td>
              <td><span class="tag candidate" style="font-size:10px">候选</span></td>
              <td><span style="font-size:11px;color:var(--muted)">未提供</span></td>
              <td><span style="font-size:11px;color:var(--muted)">待补</span></td>
              <td><RouterLink class="btn link sm" :to="`/projects/${projectId}/opportunity-detail`">详情</RouterLink></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 批量审核区 -->
    <div class="card" style="border:2px solid var(--accent);background:var(--accent-soft)">
      <div class="card-header">
        <h2>4. 批量审核区</h2>
        <span class="tag info">已选 0 张</span>
      </div>
      <div class="alert info" style="margin-bottom:10px">
        <div class="alert-body">
          <p style="margin:0;font-size:12px;color:var(--muted)">勾选候选卡片后可使用批量操作。已确认卡片仅可额外查看详情，不可重复确认。审核操作为每个对象生成独立 Review 并共享 batch_id。</p>
        </div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn primary" type="button">批量确认</button>
        <button class="btn danger" type="button">批量驳回</button>
        <button class="btn" type="button">合并</button>
        <button class="btn" type="button">拆分</button>
        <RouterLink class="btn" :to="`/projects/${projectId}/data-gaps`">检查 GATE-02</RouterLink>
      </div>
    </div>

    <!-- 关键状态区 -->
    <section style="margin-top:32px;padding-top:20px;border-top:2px solid var(--line-strong)" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下展示 P08 机会卡片列表页需要覆盖的全部关键状态，用于原型评审和 Streamlit 实现参考。</p>

      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态(无候选)</a>
        <a href="#state-locked" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">前置锁定 GATE-01</a>
        <a href="#state-gen-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">生成失败</a>
        <a href="#state-llm" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">LLM 降级</a>
        <a href="#state-readonly" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">已确认卡片只读</a>
        <a href="#state-bulk-preview" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">批量操作预览</a>
        <a href="#state-gate2-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">GATE-02 不通过</a>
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

.alert {
  display: flex; align-items: flex-start; gap: 10px; padding: 10px 14px; margin-bottom: 14px;
  border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle);
}
.alert.info { background: var(--accent-soft); border-color: #b8cbd8; }
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; color: var(--accent); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }

.card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow);
}
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }

.tag {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px;
  font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line);
}
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.candidate { background: #edf0fb; color: #475585; border-color: #bac5db; }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
input, select { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box; }

table { width: 100%; border-collapse: collapse; font-size: 12px; white-space: nowrap; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
tr:hover td { background: var(--surface-subtle); }

.checkbox-label { display: flex; align-items: center; gap: 7px; font-size: 12px; cursor: pointer; }
.checkbox-label input { width: auto; min-height: auto; margin: 0; }

.score-bar { display: flex; gap: 2px; align-items: center; }
.score-seg { width: 14px; height: 10px; border-radius: 2px; }
.score-seg.filled { background: var(--accent); }
.score-seg.half { background: var(--accent); opacity: 0.5; }
.score-seg.empty { background: var(--surface-strong); }
.score-label { font-size: 10px; color: var(--muted); margin-left: 3px; }
</style>