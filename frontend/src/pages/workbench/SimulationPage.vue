<template>
  <div class="state-section">
    <!-- 页面头部 -->
    <div class="page-head">
      <div>
        <div class="eyebrow">P12</div>
        <h1>情景模拟页</h1>
        <p>对一个重点场景执行规则型情景模拟，比较数据源变化前后的价值区间和就绪度变化。</p>
      </div>
      <div class="actions">
        <RouterLink class="btn" :to="`/projects/${projectId}/valuation`">返回 P11</RouterLink>
      </div>
    </div>

    <!-- 规则型情景模拟标识 -->
    <div class="alert info">
      <div class="alert-icon">&#9881;</div>
      <div class="alert-body">
        <strong>规则型情景模拟 <span class="sim-badge">规则引擎驱动 · 非因果预测</span></strong>
        <p>本页所有模拟结果由规则引擎基于已确认的价值变量、因果假设和数据源配置计算生成。结果表述为区间对比，不承诺实际业务效果。输入与规则版本可追溯。</p>
      </div>
    </div>

    <!-- 主状态 -->
    <section aria-label="主状态 — 模拟控制与结果">

      <!-- 1. 场景与规则选择 -->
      <div class="card">
        <div class="card-header">
          <h2>1. 场景与规则选择</h2>
          <span class="tag info">GATE-03 已验证</span>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>重点卡片</label>
            <select>
              <option>优化高优先级业务事件处理顺序</option>
            </select>
            <div class="hint">已确认重点卡片：价值变量和因果假设有效</div>
          </div>
          <div class="form-group">
            <label>模拟规则版本</label>
            <select>
              <option>已发布规则版本（待补演示数据）</option>
              <option>历史规则版本（待补演示数据）</option>
            </select>
            <div class="hint">具体版本号和更新时间由规则资产库返回，当前不补造</div>
          </div>
          <div class="form-group" style="flex:0 0 auto;min-width:auto">
            <label>&nbsp;</label>
            <button class="btn sm" type="button">查看规则版本</button>
          </div>
        </div>
      </div>

      <!-- 2. 模拟控制区 -->
      <div class="card">
        <div class="card-header">
          <h2>2. 模拟控制区</h2>
          <span class="tag info">选择基线 / 调整参数</span>
        </div>

        <div class="sim-controls">
          <div>
            <h3 style="margin-bottom:8px">基线场景</h3>
            <div class="comparison-highlight">
              <h4>当前基线数据源</h4>
              <table>
                <thead>
                  <tr><th>数据源</th><th>状态</th><th>需求重要性</th></tr>
                </thead>
                <tbody>
                  <tr><td>SRC-02 事件记录系统</td><td><span class="tag confirmed">可用</span></td><td>必需</td></tr>
                  <tr><td>SRC-03 处理工单系统</td><td><span class="tag confirmed">可用</span></td><td>必需</td></tr>
                  <tr><td>SRC-05 资源状态数据</td><td><span class="tag warning">部分可用</span></td><td>必需</td></tr>
                </tbody>
              </table>
            </div>
          </div>
          <div>
            <h3 style="margin-bottom:8px">情景参数</h3>
            <div class="sim-params">
              <div class="form-group">
                <label>模拟名称</label>
                <input type="text" value="移除资源状态数据影响分析" placeholder="输入情景名称">
              </div>
              <div class="form-group">
                <label>数据源调整</label>
                <div style="display:flex;flex-direction:column;gap:4px;padding:8px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface-subtle)">
                  <label class="checkbox-label"><input type="checkbox" checked disabled> SRC-02 事件记录系统 <span style="color:var(--muted)">(基线，不可移除)</span></label>
                  <label class="checkbox-label"><input type="checkbox" checked disabled> SRC-03 处理工单系统 <span style="color:var(--muted)">(基线，不可移除)</span></label>
                  <label class="checkbox-label"><input type="checkbox" checked> SRC-05 资源状态数据 <span style="color:var(--warning)">(勾选=包含；取消勾选=移除)</span></label>
                </div>
                <div class="hint">取消勾选数据源可模拟数据缺失对价值区间的影响</div>
              </div>
              <div class="form-group">
                <label>运行说明（可选）</label>
                <textarea placeholder="输入本次模拟的运行说明，如模拟目的、预期假设等">模拟移除 SRC-05 资源状态数据后，基线价值区间和就绪度的变化。</textarea>
              </div>
            </div>
          </div>
        </div>

        <div class="sim-actions-bar">
          <button class="btn primary" type="button">执行模拟</button>
          <button class="btn" type="button">重置为基准</button>
          <button class="btn" type="button">创建情景</button>
        </div>
      </div>

      <!-- 3. 模拟结果对比表 -->
      <div class="card">
        <div class="card-header">
          <h2>3. 模拟结果对比</h2>
          <span class="tag info">基线 vs 情景</span>
        </div>

        <div class="result-grid">
          <div class="result-box">
            <h3>基线场景 <span class="tag confirmed" style="font-size:10px">使用事件 + 处理结果 + 资源状态</span></h3>
            <div class="value-label"><span>数据就绪度</span><span>78%</span></div>
            <div class="value-label"><span>缺口状态</span><span><span class="tag warning">partial (1)</span></span></div>
            <div class="value-label"><span>价值区间（年）</span><span><strong>CNY 8,000 — 94,500</strong></span></div>
            <div style="margin-top:8px">
              <div class="value-range-bar">
                <span class="bar-label">8K</span>
                <div class="bar-track"><div class="bar-fill baseline" style="left:0%;width:60%"></div></div>
                <span class="bar-label">94.5K</span>
              </div>
            </div>
          </div>
          <div class="result-box">
            <h3>情景场景 <span class="tag warning" style="font-size:10px">移除资源状态数据</span></h3>
            <div class="value-label"><span>数据就绪度</span><span class="result-diff-down">70% <span style="color:var(--muted);font-weight:400">(↓8%)</span></span></div>
            <div class="value-label"><span>缺口状态</span><span><span class="tag failed">missing (1) + partial (1)</span></span></div>
            <div class="value-label"><span>价值区间（年）</span><span><strong class="result-diff-down">CNY 5,600 — 66,150</strong> <span style="color:var(--muted);font-weight:400">(↓30%～↓30%)</span></span></div>
            <div style="margin-top:8px">
              <div class="value-range-bar">
                <span class="bar-label">5.6K</span>
                <div class="bar-track"><div class="bar-fill scenario" style="left:0%;width:42%"></div></div>
                <span class="bar-label">66.2K</span>
              </div>
            </div>
          </div>
        </div>

        <table>
          <thead>
            <tr><th>维度</th><th>基线</th><th>情景</th><th>变化</th><th>规则依据</th></tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>数据就绪度</strong></td>
              <td>78%</td>
              <td>70%</td>
              <td><span class="result-diff-down">↓ 8%</span></td>
              <td>移除 SRC-05 后资源状态就绪度归零</td>
            </tr>
            <tr>
              <td><strong>缺口状态</strong></td>
              <td><span class="tag warning">partial</span>（资源可用性）</td>
              <td><span class="tag failed">missing</span>（资源可用性）</td>
              <td><span class="result-diff-down">partial → missing</span></td>
              <td>数据源移除后字段需求状态降级</td>
            </tr>
            <tr>
              <td><strong>价值区间下界</strong></td>
              <td>CNY 8,000</td>
              <td>CNY 5,600</td>
              <td><span class="result-diff-down">-30%</span></td>
              <td>A 和 E 系数因不确定性增加而收窄</td>
            </tr>
            <tr>
              <td><strong>价值区间上界</strong></td>
              <td>CNY 94,500</td>
              <td>CNY 66,150</td>
              <td><span class="result-diff-down">-30%</span></td>
              <td>资源状态数据缺失降低 ΔP 置信度</td>
            </tr>
            <tr>
              <td><strong>就绪度变化</strong></td>
              <td>—</td>
              <td>不提高</td>
              <td><span class="result-diff-neutral">不适用</span></td>
              <td>规则约束：移除数据源不得提高就绪度</td>
            </tr>
          </tbody>
        </table>

        <div class="sim-actions-bar" style="border-top:1px solid var(--line);margin-top:12px;padding-top:12px">
          <button class="btn primary" type="button">保存运行结果</button>
          <button class="btn" type="button">重新运行</button>
          <button class="btn" type="button">查看页面内对比</button>
          <button class="btn" type="button">复制为新情景</button>
        </div>
      </div>

      <!-- 4. 情景价值区间对比图 -->
      <div class="card">
        <div class="card-header">
          <h2>4. 情景价值区间对比</h2>
          <span class="tag info">区间可视化</span>
        </div>
        <div style="padding:4px 0">
          <div style="margin-bottom:12px">
            <div style="display:flex;align-items:center;gap:16px;margin-bottom:6px">
              <span style="font-size:12px;font-weight:700;min-width:80px">基线区间</span>
              <span style="font-size:11px;color:var(--accent);min-width:40px">CNY 8K</span>
              <div style="flex:1;height:20px;background:var(--line);border-radius:3px;position:relative">
                <div style="position:absolute;left:8%;width:52%;height:100%;background:var(--accent);border-radius:3px;opacity:0.5"></div>
              </div>
              <span style="font-size:11px;color:var(--accent);min-width:50px">CNY 94.5K</span>
            </div>
            <div style="display:flex;align-items:center;gap:16px">
              <span style="font-size:12px;font-weight:700;min-width:80px">情景区间</span>
              <span style="font-size:11px;color:var(--warning);min-width:40px">CNY 5.6K</span>
              <div style="flex:1;height:20px;background:var(--line);border-radius:3px;position:relative">
                <div style="position:absolute;left:5%;width:38%;height:100%;background:var(--warning);border-radius:3px;opacity:0.5"></div>
              </div>
              <span style="font-size:11px;color:var(--warning);min-width:50px">CNY 66.2K</span>
            </div>
          </div>
          <div style="margin-top:6px;color:var(--muted);font-size:11px">
            <p>基线区间：CNY 8,000 — 94,500 / 年（使用事件、处理结果和资源状态）</p>
            <p>情景区间：CNY 5,600 — 66,150 / 年（移除资源状态数据后收窄 30%）</p>
            <p>规则说明：情景模拟结果仅反映数据源变化对已确认变量的影响，不等同于实际收益变化。</p>
          </div>
        </div>
      </div>

      <!-- 5. 结果解释与确认区 -->
      <div class="card" style="border:2px solid var(--accent);background:var(--accent-soft)">
        <div class="card-header">
          <h2>5. 结果解释与确认区</h2>
          <span class="tag info">待确认</span>
        </div>
        <div class="form-group">
          <label>结果解释</label>
          <textarea rows="3" placeholder="输入对当前模拟结果的人工解释">模拟显示移除 SRC-05 资源状态数据后，价值区间整体收窄约 30%，资源可用性字段需求从 partial 降级为 missing。建议补充该数据源后再重新评估。</textarea>
        </div>
        <div class="form-group">
          <label>确认理由</label>
          <textarea rows="2" placeholder="输入确认理由">情景模拟结果符合规则预期，数据源减少导致价值不确定性和就绪度降低。</textarea>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn primary" type="button">确认结果解释</button>
          <RouterLink class="btn primary" :to="`/projects/${projectId}/report`">进入 P13 报告生成</RouterLink>
          <button class="btn" type="button">重新运行</button>
        </div>
      </div>

      <!-- 模拟说明与限制 -->
      <div class="alert warning">
        <div class="alert-icon">&#9888;</div>
        <div class="alert-body">
          <strong>模拟限制说明</strong>
          <p>本模拟基于规则引擎执行，结果取决于已确认的价值变量、因果假设和数据源配置。模拟结果不构成实际业务收益承诺，仅用于展示数据源变化对价值区间的规则型影响。输入快照、规则版本和运行记录可追溯。</p>
        </div>
      </div>

      <!-- 6. 执行历史 -->
      <div class="fold">
        <div class="fold-header" @click="toggleFold">
          <span>6. 执行历史</span>
          <span style="margin-left:auto;color:var(--muted)">待补演示数据</span>
        </div>
        <div class="fold-body" v-show="isFoldOpen">
          <table>
            <thead>
              <tr><th>执行 ID</th><th>情景名称</th><th>基线数据源</th><th>模拟操作</th><th>规则版本</th><th>运行时间</th><th>状态</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr>
                <td colspan="8" style="color:var(--muted);text-align:center">通用演示数据未提供历史运行 ID、规则版本或运行时间；不补造模拟执行记录。实际运行后由 Domain Core 写入 RuleRun/SimulationRun。</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </section>

    <!-- 关键状态区 -->
    <section style="margin-top:32px;padding-top:20px;border-top:2px solid var(--line-strong)" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下展示 P12 情景模拟页需要覆盖的全部关键状态，用于原型评审和 Streamlit 实现参考。</p>
      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态</a>
        <a href="#state-locked" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">前置锁定</a>
        <a href="#state-param-invalid" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">参数不合法</a>
        <a href="#state-running" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">模拟执行中</a>
        <a href="#state-diff-large" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">结果差异过大需确认</a>
        <a href="#state-readonly" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">历史情景只读</a>
        <a href="#state-rule-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">规则执行失败</a>
        <a href="#state-llm" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">LLM 降级不影响</a>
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
.alert.info { background: var(--accent-soft); border-color: #b8cbd8; }
.alert.warning { background: var(--warning-soft); border-color: #d5c9ae; }
.alert-icon { flex: 0 0 auto; font-size: 15px; margin-top: 1px; color: var(--accent); }
.alert.warning .alert-icon { color: var(--warning); }
.alert-body { min-width: 0; flex: 1; }
.alert-body strong { display: block; margin-bottom: 2px; }

.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }

.tag { display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px; font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line); }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.failed { background: var(--danger-soft); color: var(--danger); border-color: #d5bebe; }

.sim-badge { display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; background: var(--revalidation-soft); color: var(--revalidation); border: 1px solid #c5bdd6; border-radius: 3px; font-size: 11px; font-weight: 700; letter-spacing: 0.05em; margin-left: 8px; }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-group .hint { color: var(--soft); font-size: 11px; margin-top: 4px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
input[type="text"], select, textarea { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box; }
textarea { min-height: 60px; resize: vertical; }

.sim-controls { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 10px; }
.sim-controls h3 { margin: 0 0 8px; font-size: 13px; }
.comparison-highlight { padding: 12px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle); }
.comparison-highlight h4 { margin: 0 0 8px; font-size: 12px; color: var(--muted); }
.sim-params { display: flex; flex-direction: column; gap: 12px; }
.checkbox-label { display: flex; align-items: center; gap: 7px; font-size: 12px; cursor: pointer; }

table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
tr:hover td { background: var(--surface-subtle); }

.sim-actions-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; padding: 12px 0 0; border-top: 1px solid var(--line); }

.result-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
.result-box { padding: 14px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface-subtle); }
.result-box h3 { margin: 0 0 8px; font-size: 14px; display: flex; align-items: center; gap: 6px; }
.value-label { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid var(--line); font-size: 12px; }
.value-label:last-child { border-bottom: none; }
.value-label span:last-child { font-weight: 700; color: var(--text); }
.result-diff-down { color: var(--success); }
.result-diff-neutral { color: var(--muted); }

.value-range-bar { display: flex; align-items: center; gap: 8px; margin: 4px 0; }
.value-range-bar .bar-track { flex: 1; height: 8px; background: var(--line); border-radius: 4px; position: relative; }
.value-range-bar .bar-fill { position: absolute; top: 0; height: 100%; border-radius: 4px; }
.value-range-bar .bar-fill.baseline { background: var(--accent); }
.value-range-bar .bar-fill.scenario { background: var(--warning); }
.value-range-bar .bar-label { font-size: 11px; font-weight: 600; min-width: 40px; }

.fold { margin-bottom: 10px; }
.fold-header { display: flex; align-items: center; gap: 6px; padding: 8px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); cursor: pointer; font-size: 12px; font-weight: 700; }
.fold-header:hover { background: #eef0f3; }
.fold-body { padding: 12px; border: 1px solid var(--line); border-top: none; border-radius: 0 0 var(--radius) var(--radius); }
</style>