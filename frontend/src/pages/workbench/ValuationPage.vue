<template>
  <div class="state-section">
    <!-- 页面头部 -->
    <div class="page-head">
      <div>
        <div class="eyebrow">P11</div>
        <h1>价值估算页</h1>
        <p>计算并审核价值区间，维护假设台账，完成重点卡片因果假设 GATE-03。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn sm" :to="`/projects/${projectId}/data-gaps`">返回 P10</RouterLink>
      </div>
    </div>

    <!-- GATE-02 通过提示 -->
    <div class="alert success">
      <div class="alert-icon">&#10003;</div>
      <div class="alert-body">
        <strong>GATE-02 已通过</strong>
        <p>机会卡片已确认。当前可对确认卡片执行价值估算与因果假设审核，完成后可进入情景模拟。</p>
      </div>
    </div>

    <!-- 1. 价值摘要与 GATE-03 进度 -->
    <div class="card">
      <div class="card-header">
        <h2>1. 价值摘要与 GATE-03 进度</h2>
        <span class="tag info">重点卡片: 效率提升 — 工单闭环优化</span>
      </div>

      <div class="value-result">
        <div class="value-card">
          <div class="val lower">¥8,000</div>
          <div class="lbl">年价值下界 (V<sub>lower</sub>)</div>
          <div class="lbl">A×ΔP×F×E: 2000×0.08×100×0.50</div>
        </div>
        <div class="value-card">
          <div class="val upper">¥94,500</div>
          <div class="lbl">年价值上界 (V<sub>upper</sub>)</div>
          <div class="lbl">A×ΔP×F×E: 5000×0.15×180×0.70</div>
        </div>
        <div class="value-card">
          <div class="val formula">V = A × ΔP × F × E</div>
          <div class="lbl">计算公式</div>
          <div class="lbl" style="margin-top:4px;font-size:11px;color:var(--soft)">A: 单次动作价值 &nbsp; ΔP: 判断改善 &nbsp; F: 年频次 &nbsp; E: 可审计系数</div>
        </div>
      </div>

      <div class="progress-bar-container">
        <span style="font-size:12px;font-weight:700;white-space:nowrap">GATE-03 进度</span>
        <div class="progress-track">
          <div class="progress-fill" style="width:60%"></div>
        </div>
        <span class="progress-label">3 / 5 变量已确认 &nbsp; 2 / 3 假设已通过</span>
      </div>

      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn primary" type="button">刷新估算</button>
        <button class="btn" type="button">检查 GATE-03</button>
      </div>
    </div>

    <!-- 2. 价值变量表 -->
    <div class="card">
      <div class="card-header">
        <h2>2. 价值变量表</h2>
        <span class="tag info">4 个变量 &nbsp; 3 已确认 &nbsp; 1 待审核</span>
      </div>

      <div class="scroll-table-wrap">
        <table>
          <thead>
            <tr>
              <th style="width:32px"><div class="checkbox-label"><input type="checkbox"></div></th>
              <th>变量</th>
              <th>说明</th>
              <th>来源</th>
              <th>下界</th>
              <th>上界</th>
              <th>单位</th>
              <th>状态</th>
              <th>引用卡片</th>
              <th>审核状态</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><div class="checkbox-label"><input type="checkbox" checked></div></td>
              <td><b>A</b></td>
              <td>单次动作价值</td>
              <td>卡片 #OCC-001</td>
              <td>2,000</td>
              <td>5,000</td>
              <td>CNY/次</td>
              <td><span class="tag confirmed">已确认</span></td>
              <td>2</td>
              <td><span class="tag confirmed">已通过</span></td>
            </tr>
            <tr>
              <td><div class="checkbox-label"><input type="checkbox" checked></div></td>
              <td><b>ΔP</b></td>
              <td>判断改善区间</td>
              <td>卡片 #OCC-001</td>
              <td>0.08</td>
              <td>0.15</td>
              <td>比例</td>
              <td><span class="tag confirmed">已确认</span></td>
              <td>2</td>
              <td><span class="tag confirmed">已通过</span></td>
            </tr>
            <tr>
              <td><div class="checkbox-label"><input type="checkbox" checked></div></td>
              <td><b>F</b></td>
              <td>年频次</td>
              <td>卡片 #OCC-001, #OCC-003</td>
              <td>100</td>
              <td>180</td>
              <td>次/年</td>
              <td><span class="tag confirmed">已确认</span></td>
              <td>2</td>
              <td><span class="tag confirmed">已通过</span></td>
            </tr>
            <tr>
              <td><div class="checkbox-label"><input type="checkbox"></div></td>
              <td><b>E</b></td>
              <td>可审计系数</td>
              <td>卡片 #OCC-001</td>
              <td>0.50</td>
              <td>0.70</td>
              <td>比例</td>
              <td><span class="tag draft">待确认</span></td>
              <td>1</td>
              <td><span class="tag warning">待审核</span></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="select-all-bar">
        <div class="checkbox-label"><input type="checkbox" checked> <span>已选 <b>3</b> 个变量</span></div>
        <span style="color:var(--soft);margin-left:8px">批量: </span>
        <button class="btn sm" type="button">批量确认</button>
        <button class="btn sm" type="button">批量驳回</button>
        <button class="btn sm" type="button">修改变量</button>
      </div>
    </div>

    <!-- 3. 选中变量详情 -->
    <div class="card">
      <div class="card-header">
        <h2>3. 变量详情 — <code>E</code> (可审计系数)</h2>
        <span class="tag draft">待确认</span>
      </div>

      <div class="detail-grid">
        <div class="detail-item"><span class="dl">变量名</span><span class="dd"><code>E</code></span></div>
        <div class="detail-item"><span class="dl">说明</span><span class="dd">可审计系数，衡量改善效果中可归因于本项目的比例</span></div>
        <div class="detail-item"><span class="dl">来源追溯</span><span class="dd">卡片 #OCC-001「效率提升 — 工单闭环优化」</span></div>
        <div class="detail-item"><span class="dl">下界</span><span class="dd">0.50</span></div>
        <div class="detail-item"><span class="dl">上界</span><span class="dd">0.70</span></div>
        <div class="detail-item"><span class="dl">单位</span><span class="dd">比例</span></div>
        <div class="detail-item"><span class="dl">责任人</span><span class="dd">产品/知识工程师 A</span></div>
        <div class="detail-item"><span class="dl">置信度</span><span class="dd">中 (0.6)</span></div>
        <div class="detail-item"><span class="dl">客户确认</span><span class="dd">待确认</span></div>
      </div>

      <hr class="divider">

      <h3 style="margin-bottom:6px">假设说明</h3>
      <p style="margin-bottom:8px;font-size:12px;color:var(--muted)">改善效果中约 50%-70% 可归因于系统优化而非外部因素。通用演示数据未提供该假设的来源系统或引用编号，因此只能作为待确认假设展示，需客户业务专家补充依据后确认。</p>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn sm" type="button">查看依据</button>
        <button class="btn sm primary" type="button">确认变量</button>
        <button class="btn sm" type="button">驳回变量</button>
      </div>
    </div>

    <!-- 4. 因果假设审核区 -->
    <div class="card" style="border:2px solid var(--line-strong)">
      <div class="card-header">
        <h2>4. 因果假设审核区</h2>
        <span class="tag info">2 / 3 假设已通过</span>
      </div>

      <div class="assumption-row">
        <div class="assumption-head">
          <div>
            <strong>假设 1</strong>
            <span class="assumption-chain">A↑ → 价值↑ (单次动作价值提高直接增加年价值)</span>
          </div>
          <span class="tag confirmed">已通过</span>
        </div>
        <div class="evi-counter">
          <span><span style="color:var(--success)">&#9650;</span> 证据 <b>2</b></span>
          <span><span style="color:var(--danger)">&#9660;</span> 反证 <b>0</b></span>
          <span style="color:var(--muted)">验证状态: <b>已确认</b></span>
          <span style="color:var(--muted)">来源: 规则引擎 R-VAL-001</span>
        </div>
      </div>

      <div class="assumption-row">
        <div class="assumption-head">
          <div>
            <strong>假设 2</strong>
            <span class="assumption-chain">ΔP↑ → 价值↑ (判断改善比例提高使有效动作增加)</span>
          </div>
          <span class="tag confirmed">已通过</span>
        </div>
        <div class="evi-counter">
          <span><span style="color:var(--success)">&#9650;</span> 证据 <b>1</b></span>
          <span><span style="color:var(--danger)">&#9660;</span> 反证 <b>0</b></span>
          <span style="color:var(--muted)">验证状态: <b>已确认</b></span>
          <span style="color:var(--muted)">来源: 人工创建</span>
        </div>
      </div>

      <div class="assumption-row" style="background:var(--warning-soft);border-color:#d5c9ae">
        <div class="assumption-head">
          <div>
            <strong>假设 3</strong>
            <span class="assumption-chain">E↑ → 价值↑ (可审计系数高则价值归因充分)</span>
            <span class="tag warning" style="margin-left:6px">待审核</span>
          </div>
          <div style="display:flex;gap:6px">
            <button class="btn xs success" type="button">确认</button>
            <button class="btn xs" type="button">驳回</button>
          </div>
        </div>
        <div class="evi-counter">
          <span><span style="color:var(--success)">&#9650;</span> 证据 <b>1</b></span>
          <span><span style="color:var(--danger)">&#9660;</span> 反证 <b>1</b></span>
          <span style="color:var(--muted)">验证状态: <b>需补充</b></span>
          <span style="color:var(--warning);font-weight:600">⚠ 来源不明确: 证据来源未记录</span>
        </div>
        <div style="margin-top:6px;font-size:12px;padding:6px 8px;background:var(--surface-subtle);border-radius:3px">
          <strong style="color:var(--warning)">需关注：</strong>证据未记录来源系统，反证表明客户同类型项目此前归因率仅 35%。建议核实后补充来源说明或调整区间。
        </div>
      </div>

      <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn sm" type="button">生成候选假设</button>
        <button class="btn sm" type="button">批量确认假设</button>
        <button class="btn sm" type="button">批量驳回假设</button>
        <span class="tag llm" style="margin-left:auto">LLM 建议可用</span>
      </div>
    </div>

    <!-- 5. 审核历史 -->
    <div class="fold">
      <div class="fold-header" @click="toggleFold">
        <span>5. 审核历史与操作审计</span>
        <span style="margin-left:auto;color:var(--muted)">待补演示数据</span>
      </div>
      <div class="fold-body" v-show="isFoldOpen">
        <table>
          <thead>
            <tr><th>时间</th><th>对象</th><th>动作</th><th>审核人</th><th>理由摘要</th></tr>
          </thead>
          <tbody>
            <tr><td colspan="5" style="color:var(--muted);text-align:center">通用演示数据未提供 Review 明细，不补造审核人、时间、理由或客户历史数据。实际实现中每次变量或假设确认都必须写入 Review。</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 关键状态区 -->
    <section style="margin-top:32px;padding-top:20px;border-top:2px solid var(--line-strong)" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下展示 P11 价值估算页需要覆盖的全部关键状态，用于原型评审和 Streamlit 实现参考。</p>
      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-p11-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态(无变量)</a>
        <a href="#state-p11-locked" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">前置锁定(GATE-02未通过)</a>
        <a href="#state-p11-conflict" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">变量冲突</a>
        <a href="#state-p11-ambiguous" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">假设歧义/来源不明确</a>
        <a href="#state-p11-gate3-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">GATE-03检查不通过</a>
        <a href="#state-p11-readonly" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">已确认只读</a>
        <a href="#state-p11-revalidation" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">需重审(上游变更)</a>
        <a href="#state-p11-llm" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">LLM建议不可用</a>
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
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; color: var(--success); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }

.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }

.tag { display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px; font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line); }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.llm { background: #e8f0f4; color: #2a5f7a; border-color: #b8cdd8; }

.value-result { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin-bottom: 14px; }
.value-card { padding: 14px 16px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); }
.value-card .val { font-size: 22px; font-weight: 750; line-height: 1.2; margin-bottom: 4px; }
.value-card .val.lower { color: var(--success); }
.value-card .val.upper { color: var(--accent); }
.value-card .val.formula { color: var(--text); font-size: 13px; font-family: var(--mono); }
.value-card .lbl { font-size: 11px; color: var(--muted); }

.progress-bar-container { display: flex; align-items: center; gap: 6px; margin-bottom: 14px; }
.progress-track { flex: 1; height: 8px; background: var(--surface-strong); border-radius: 4px; overflow: hidden; }
.progress-fill { height: 100%; background: var(--success); border-radius: 4px; transition: width 0.3s; }
.progress-label { font-size: 12px; color: var(--muted); white-space: nowrap; }

.scroll-table-wrap { max-height: 360px; overflow-y: auto; border: 1px solid var(--line); border-radius: var(--radius); margin-bottom: 10px; }
table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); white-space: nowrap; background: var(--surface); position: sticky; top: 0; z-index: 1; }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: middle; }
tr:hover td { background: var(--surface-subtle); }

.checkbox-label { display: flex; align-items: center; gap: 7px; font-size: 12px; cursor: pointer; }

.select-all-bar { display: flex; align-items: center; gap: 10px; padding: 8px 0; font-size: 12px; }

.detail-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 8px 16px; margin-bottom: 10px; }
.detail-item { display: flex; flex-direction: column; gap: 2px; }
.detail-item .dl { color: var(--muted); font-size: 11px; }
.detail-item .dd { font-size: 13px; font-weight: 600; }

.divider { border: none; border-top: 1px solid var(--line); margin: 16px 0; }

.assumption-row { padding: 10px 12px; border: 1px solid var(--line); border-radius: var(--radius); margin-bottom: 8px; background: var(--surface); }
.assumption-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
.assumption-chain { font-family: var(--mono); font-size: 12px; color: var(--text); margin-left: 6px; }
.evi-counter { display: flex; gap: 16px; font-size: 12px; }
.evi-counter span { display: flex; align-items: center; gap: 4px; }

.fold { margin-bottom: 10px; }
.fold-header { display: flex; align-items: center; gap: 6px; padding: 8px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); cursor: pointer; font-size: 12px; font-weight: 700; }
.fold-header:hover { background: #eef0f3; }
.fold-body { padding: 12px; border: 1px solid var(--line); border-top: none; border-radius: 0 0 var(--radius) var(--radius); }
</style>