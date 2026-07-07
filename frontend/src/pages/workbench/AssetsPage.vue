<template>
  <div class="state-section">
    <!-- 页面头部 -->
    <div class="page-head">
      <div>
        <div class="eyebrow">P14</div>
        <h1>资产回写页</h1>
        <p>将已确认的诊断成果（字段别名、对象定义、卡片模板、报告模板）逐项审核并版本化回写至内部资产库。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}`">返回 P03</RouterLink>
        <button class="btn" type="button">查看已发布资产</button>
      </div>
    </div>

    <!-- 前置说明：资产回写职责分离 -->
    <div class="alert info">
      <div class="alert-icon">&#9432;</div>
      <div class="alert-body">
        <strong>回写说明</strong>
        <p>本页是内部资产库的唯一正式回写入口。产品/知识工程师可以对候选资产进行批准、驳回或修改决策；技术负责人执行已批准资产的版本化发布。批准与发布职责分离。所有候选资产须可追溯到已确认项目对象。</p>
      </div>
    </div>

    <!-- 资产摘要与回写进度 -->
    <div class="card">
      <div class="card-header">
        <h2>资产摘要与回写进度</h2>
        <span class="tag info">候选资产待处置</span>
      </div>
      <div class="summary-grid">
        <div class="summary-card"><div class="value" style="color:var(--accent)">4</div><div class="label">候选资产总数</div></div>
        <div class="summary-card"><div class="value" style="color:var(--success)">2</div><div class="label">已批准待发布</div></div>
        <div class="summary-card"><div class="value" style="color:var(--danger)">0</div><div class="label">已驳回</div></div>
        <div class="summary-card"><div class="value" style="color:var(--warning)">1</div><div class="label">待决策</div></div>
        <div class="summary-card"><div class="value" style="color:var(--muted)">1</div><div class="label">版本冲突</div></div>
      </div>
      <div style="display:flex;align-items:center;gap:12px;margin-top:4px">
        <span style="font-size:12px;color:var(--muted)">处置完成率</span>
        <div class="progress-bar" style="flex:1;max-width:300px">
          <div class="progress-track"><div class="progress-fill" style="width:75%"></div></div>
          <span class="progress-label">75% (3/4)</span>
        </div>
        <span style="font-size:12px;color:var(--muted)">批准发布率</span>
        <div class="progress-bar" style="flex:1;max-width:300px">
          <div class="progress-track"><div class="progress-fill" style="width:67%"></div></div>
          <span class="progress-label">67% (2/3 已批准)</span>
        </div>
      </div>
    </div>

    <!-- 筛选区 -->
    <div class="card">
      <div class="card-header">
        <h2>筛选与批量操作</h2>
        <span class="tag info">筛选条件</span>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>资产类型</label>
          <select>
            <option>全部类型</option>
            <option>字段别名</option>
            <option>对象定义</option>
            <option>卡片模板</option>
            <option>报告模板</option>
          </select>
        </div>
        <div class="form-group">
          <label>处置决策</label>
          <select>
            <option>全部</option>
            <option>待决策</option>
            <option>已批准</option>
            <option>已驳回</option>
            <option>不复用</option>
          </select>
        </div>
        <div class="form-group">
          <label>回写状态</label>
          <select>
            <option>全部</option>
            <option>待发布</option>
            <option>已发布</option>
            <option>发布失败</option>
            <option>版本冲突</option>
          </select>
        </div>
        <div class="form-group" style="flex:0 0 auto;align-self:flex-end">
          <button class="btn sm" type="button">刷新候选</button>
        </div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">
        <button class="btn success" type="button">预览批量批准</button>
        <button class="btn danger" type="button">预览批量驳回</button>
        <button class="btn" type="button">预览修改后发布</button>
        <button class="btn" type="button">生成增量清单</button>
      </div>
    </div>

    <!-- 候选资产表 -->
    <div class="card">
      <div class="card-header">
        <h2>候选资产列表</h2>
        <span class="tag info">4 项候选</span>
      </div>
      <table>
        <thead>
          <tr>
            <th style="width:32px"><label class="checkbox-label"><input type="checkbox"></label></th>
            <th>资产类型</th>
            <th>名称</th>
            <th>来源项目</th>
            <th>来源对象</th>
            <th>价值证据</th>
            <th>审核状态</th>
            <th>回写状态</th>
            <th style="width:100px">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><label class="checkbox-label"><input type="checkbox" checked></label></td>
            <td><span class="tag info">字段别名</span></td>
            <td><code>priority_level</code> → 事件优先级</td>
            <td>核心业务运营效率诊断</td>
            <td>SRC-02 事件记录系统</td>
            <td>待补演示数据</td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="tag info">待发布</span></td>
            <td>
              <div style="display:flex;gap:4px">
                <button class="btn sm success" type="button">批准</button>
                <button class="btn sm" type="button">修改</button>
              </div>
            </td>
          </tr>
          <tr>
            <td><label class="checkbox-label"><input type="checkbox" checked></label></td>
            <td><span class="tag info">对象定义</span></td>
            <td>业务事件对象</td>
            <td>核心业务运营效率诊断</td>
            <td>P07 对象映射</td>
            <td>待补演示数据</td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="tag info">待发布</span></td>
            <td>
              <div style="display:flex;gap:4px">
                <button class="btn sm success" type="button">批准</button>
                <button class="btn sm" type="button">修改</button>
              </div>
            </td>
          </tr>
          <tr>
            <td><label class="checkbox-label"><input type="checkbox"></label></td>
            <td><span class="tag info">卡片模板</span></td>
            <td>优化高优先级事件处理顺序</td>
            <td>核心业务运营效率诊断</td>
            <td>卡片 OP-001</td>
            <td>待补演示数据</td>
            <td><span class="tag confirmed">已确认</span></td>
            <td><span class="tag revalidation">版本冲突</span></td>
            <td>
              <div style="display:flex;gap:4px">
                <button class="btn sm" type="button" disabled>冲突</button>
                <button class="btn sm" type="button">详情</button>
              </div>
            </td>
          </tr>
          <tr>
            <td><label class="checkbox-label"><input type="checkbox"></label></td>
            <td><span class="tag info">报告模板</span></td>
            <td>核心业务运营效率诊断报告模板</td>
            <td>核心业务运营效率诊断</td>
            <td>P13 报告生成</td>
            <td>待补演示数据</td>
            <td><span class="tag draft">草稿</span></td>
            <td><span class="tag locked">待决策</span></td>
            <td>
              <div style="display:flex;gap:4px">
                <button class="btn sm" type="button">查看</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 选中资产详情 -->
    <div class="card">
      <div class="card-header">
        <h2>选中资产详情</h2>
        <span class="tag info">已选 2 项</span>
      </div>
      <div class="alert info" style="margin-bottom:10px">
        <div class="alert-body">
          <p>已选中 <strong>2</strong> 项待发布资产。请先在页面内确认区核对适用范围、脱敏状态、跳过项和影响范围，再执行提交。</p>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:10px">
        <div style="padding:12px;background:var(--surface-subtle);border:1px solid var(--line);border-radius:var(--radius)">
          <h3 style="margin-bottom:6px">字段别名：<code>priority_level</code> → 事件优先级</h3>
          <dl class="asset-detail-grid">
            <dt>来源项目</dt><dd>核心业务运营效率诊断 (CLIENT-A)</dd>
            <dt>适用行业</dt><dd>通用 / 事件驱动型业务</dd>
            <dt>适用范围</dt><dd>内部资产库 — 字段别名</dd>
            <dt>脱敏检查</dt><dd><span class="tag confirmed">通过</span></dd>
            <dt>版本</dt><dd>待补演示数据</dd>
            <dt>价值证据</dt><dd>待补演示数据</dd>
          </dl>
        </div>
        <div style="padding:12px;background:var(--surface-subtle);border:1px solid var(--line);border-radius:var(--radius)">
          <h3 style="margin-bottom:6px">对象定义：业务事件对象</h3>
          <dl class="asset-detail-grid">
            <dt>来源项目</dt><dd>核心业务运营效率诊断 (CLIENT-A)</dd>
            <dt>适用行业</dt><dd>通用 / 事件驱动型业务</dd>
            <dt>适用范围</dt><dd>内部资产库 — 对象定义</dd>
            <dt>脱敏检查</dt><dd><span class="tag confirmed">通过</span></dd>
            <dt>版本</dt><dd>待补演示数据</dd>
            <dt>支撑字段</dt><dd>待补演示数据</dd>
          </dl>
        </div>
      </div>
      <div class="form-group">
        <label>发布备注（可选）</label>
        <textarea rows="2" placeholder="请输入发布备注，说明新增资产的来源和适用场景">来自 CLIENT-A 核心业务运营效率诊断项目的已验证字段别名和对象定义。</textarea>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">
        <button class="btn primary" type="button">确认提交批量批准（2 项）</button>
        <button class="btn" type="button">标记为可复用候选</button>
        <button class="btn danger" type="button">驳回选中项</button>
      </div>
    </div>

    <!-- 已发布资产历史 -->
    <div class="fold">
      <div class="fold-header" @click="toggleFold">
        <span>已发布资产历史</span>
        <span style="margin-left:auto;color:var(--muted)">待补演示数据</span>
      </div>
      <div class="fold-body" v-show="isFoldOpen">
        <table>
          <thead>
            <tr><th>资产名称</th><th>类型</th><th>版本</th><th>发布人</th><th>发布时间</th><th>状态</th><th>引用次数</th></tr>
          </thead>
          <tbody>
            <tr>
              <td colspan="7">
                <div class="empty-box" style="text-align:center;padding:20px 0;color:var(--muted)">
                  <strong style="display:block;color:var(--text);margin-bottom:4px">暂无可展示的已发布资产历史</strong>
                  <p style="margin:0;font-size:12px">通用演示数据未提供发布人、发布时间、资产库 ID 或引用次数；不补造版本记录。</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
        <div style="margin-top:10px;display:flex;gap:8px">
          <button class="btn sm" type="button">查看全部已发布资产</button>
        </div>
      </div>
    </div>

    <!-- 关键状态区 -->
    <section class="state-section-idx" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下展示 P14 资产回写页需要覆盖的全部关键状态，用于原型评审和 Streamlit 实现参考。</p>
      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态</a>
        <a href="#state-locked" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">前置锁定</a>
        <a href="#state-version-conflict" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">版本冲突</a>
        <a href="#state-publish-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">发布事务失败</a>
        <a href="#state-published" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">已发布只读</a>
        <a href="#state-recall" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">需撤回</a>
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{
  projectId: string
}>()

const isFoldOpen = ref(false)
const toggleFold = () => {
  isFoldOpen.value = !isFoldOpen.value
}
</script>

<style scoped>
.state-section { padding-bottom: 42px; }
.page-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 20px; margin-bottom: 14px; }
.eyebrow { margin-bottom: 3px; color: var(--accent); font-size: 11px; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; }
h1, h2, h3, p { margin-top: 0; }
h1 { margin-bottom: 5px; font-size: 24px; line-height: 1.25; }
h2 { margin-bottom: 3px; font-size: 15px; }
h3 { margin-bottom: 4px; font-size: 13px; }
p { margin-bottom: 0; color: var(--muted); }
.actions { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; }

.alert { display: flex; align-items: flex-start; gap: 10px; padding: 10px 14px; margin-bottom: 14px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle); }
.alert.info { background: var(--accent-soft); border-color: #b8cbd8; }
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; }
.alert.info .alert-icon { color: var(--accent); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }
.alert-body p { margin: 0; color: var(--muted); font-size: 12px; }

.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }

.tag { display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px; font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line); }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.locked { background: #f0f0f0; color: var(--muted); border-color: var(--line); }
.tag.revalidation { background: var(--revalidation-soft); color: var(--revalidation); border-color: #cbc2d8; }

.summary-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 10px; margin-bottom: 14px; }
.summary-card { padding: 12px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); text-align: center; }
.summary-card .value { font-size: 24px; font-weight: 700; color: var(--text); line-height: 1.2; }
.summary-card .label { font-size: 11px; color: var(--muted); margin-top: 3px; }

.progress-bar { display: flex; align-items: center; gap: 6px; }
.progress-track { flex: 1; height: 6px; background: var(--line); border-radius: 3px; overflow: hidden; }
.progress-fill { height: 100%; background: var(--success); border-radius: 3px; transition: width 0.3s; }
.progress-label { font-size: 11px; color: var(--muted); white-space: nowrap; }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
select, textarea { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box; }
textarea { resize: vertical; }

table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); white-space: nowrap; }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: middle; }
tr:hover td { background: #f9fafb; }
.checkbox-label { display: flex; align-items: center; gap: 7px; font-size: 12px; cursor: pointer; margin: 0; }
.checkbox-label input { margin: 0; }

.asset-detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; margin-bottom: 10px; }
.asset-detail-grid dt { font-size: 11px; color: var(--muted); font-weight: 600; }
.asset-detail-grid dd { margin: 0; font-size: 12px; }

.fold { margin-bottom: 10px; }
.fold-header { display: flex; align-items: center; gap: 6px; padding: 8px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); cursor: pointer; font-size: 12px; font-weight: 700; }
.fold-header:hover { background: #eef0f3; }
.fold-body { padding: 12px; border: 1px solid var(--line); border-top: none; border-radius: 0 0 var(--radius) var(--radius); }

.state-section-idx { margin-top: 32px; padding-top: 20px; border-top: 2px solid var(--line-strong); }
</style>