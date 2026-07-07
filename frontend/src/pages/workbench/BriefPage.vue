<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">P04 · N02 · M02</div>
        <h1>业务简报</h1>
        <p class="page-desc">录入和确认最小业务上下文。当前为可编辑草稿/审核中主状态：必填项已补齐，尚未提交人工确认，P05 字段导入仍保持锁定。</p>
      </div>
      <div class="page-status" aria-label="业务简报主状态">
        <div class="row"><span>BusinessBrief</span><strong class="mono">v0 draft</strong></div>
        <div class="row"><span>review_status</span><strong class="mono">in_review</strong></div>
        <div class="row"><span>必填完整度</span><strong>6/6</strong></div>
        <div class="row"><span>下一步</span><strong>P05 待解锁</strong></div>
      </div>
    </div>

    <div class="notice">
      <div>
        <strong>确认前仍属于内部草稿</strong>
        <p>AI 只能辅助整理访谈记录，未确认内容不得进入报告。确认业务简报必须填写理由，并由 Domain Core 同事务写入版本、状态和 Review。</p>
      </div>
      <div class="tag-row">
        <span class="tag waiting">候选，待人工审核</span>
        <span class="tag pass">规则校验可通过</span>
        <span class="tag locked">P05 锁定</span>
      </div>
    </div>

    <div class="layout">
      <div class="stack">
        <section class="section">
          <div class="section-head">
            <div>
              <h2>完整度与状态摘要</h2>
              <p>最低业务上下文已具备，但确认动作尚未发生；空缺演示数据保持空态，不补造人员、时间或 Review。</p>
            </div>
            <div class="tag-row">
              <span class="tag mono">BusinessBrief.v0</span>
              <span class="tag waiting">in_review</span>
              <span class="tag">ReviewHistory 为空</span>
            </div>
          </div>
          <div class="section-body">
            <div class="metric-grid">
              <div class="metric-box">
                <span>必填字段</span>
                <strong>6/6 已填写</strong>
                <em>KPI、流程、责任人、频次、代价齐备</em>
              </div>
              <div class="metric-box">
                <span>逻辑冲突</span>
                <strong>0 项</strong>
                <em>等待提交前再次校验</em>
              </div>
              <div class="metric-box">
                <span>确认记录</span>
                <strong>暂无</strong>
                <em>确认后生成 Review(action=confirm)</em>
              </div>
              <div class="metric-box">
                <span>下游解锁</span>
                <strong>P05 未解锁</strong>
                <em>BusinessBrief=confirmed 后开放</em>
              </div>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <h2>目标与 KPI</h2>
              <p>KPI 名称必填；单位、基线和目标值未在通用演示数据中提供，保留为空，不影响最小确认。</p>
            </div>
            <span class="tag pass">必填已完整</span>
          </div>
          <div class="section-body">
            <div class="form-grid">
              <div class="form-field">
                <label for="industry">行业</label>
                <input id="industry" v-model="form.industry" :disabled="!isEditable">
              </div>
              <div class="form-field span-2">
                <label for="business-goal">业务目标</label>
                <input id="business-goal" v-model="form.businessGoal" :disabled="!isEditable">
              </div>
              <div class="form-field span-2">
                <label for="kpi-name">目标 KPI 名称</label>
                <input id="kpi-name" v-model="form.kpiName" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="kpi-unit">KPI 单位</label>
                <input id="kpi-unit" v-model="form.kpiUnit" placeholder="未提供，可为空" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="kpi-baseline">当前基线</label>
                <input id="kpi-baseline" v-model="form.kpiBaseline" placeholder="未提供，可为空" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="kpi-target">目标值</label>
                <input id="kpi-target" v-model="form.kpiTarget" placeholder="未提供，可为空" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="kpi-note">口径说明</label>
                <input id="kpi-note" v-model="form.kpiNote" placeholder="待后续访谈补充" :disabled="!isEditable">
              </div>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <h2>当前决策、频次与代价</h2>
              <p>当前判断流程、业务责任人、判断频次和低效代价均为确认前硬条件。</p>
            </div>
            <span class="tag pass">确认条件满足</span>
          </div>
          <div class="section-body">
            <div class="form-grid">
              <div class="form-field span-3">
                <label for="decision-flow">当前判断流程</label>
                <textarea id="decision-flow" v-model="form.decisionFlow" :disabled="!isEditable"></textarea>
              </div>
              <div class="form-field">
                <label for="owner">业务责任人</label>
                <input id="owner" v-model="form.owner" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="frequency">判断频次</label>
                <input id="frequency" v-model="form.frequency" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="action">执行动作</label>
                <input id="action" v-model="form.action" :disabled="!isEditable">
              </div>
              <div class="form-field span-3">
                <label for="cost">错误或低效代价</label>
                <textarea id="cost" v-model="form.cost" :disabled="!isEditable"></textarea>
                <div class="field-note">代价保持描述，不转换为单点收益或承诺。</div>
              </div>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <h2>当前使用数据</h2>
              <p>这里只说明业务判断中已经提到的数据，不在 P04 直接创建 P05 的 DataSource 或 DataField。</p>
            </div>
            <span class="tag mono">BusinessBrief 附属事实</span>
          </div>
          <div class="section-body">
            <table aria-label="当前使用数据表">
              <thead>
                <tr>
                  <th style="width:22%;">数据源</th>
                  <th>用途</th>
                  <th style="width:18%;">负责人</th>
                  <th style="width:18%;">确认状态</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>核心业务记录</td>
                  <td>支撑当前业务记录和主体状态说明，后续在 P05/P06 中再确认字段级证据。</td>
                  <td class="muted">待补充</td>
                  <td><span class="tag waiting">业务简报草稿</span></td>
                </tr>
                <tr>
                  <td>事件记录</td>
                  <td>用于描述事件等级和事件处理优先级判断。</td>
                  <td class="muted">待补充</td>
                  <td><span class="tag waiting">业务简报草稿</span></td>
                </tr>
                <tr>
                  <td>处理工单</td>
                  <td>用于描述处理动作、历史处理结果和闭环时长。</td>
                  <td class="muted">待补充</td>
                  <td><span class="tag waiting">业务简报草稿</span></td>
                </tr>
                <tr>
                  <td>结果评价</td>
                  <td>用于后续观察处理结果质量，当前不进入价值承诺。</td>
                  <td class="muted">待补充</td>
                  <td><span class="tag waiting">业务简报草稿</span></td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <h2>联系人与专家意见</h2>
              <p>通用演示数据未提供联系人和专家意见，页面保留代录入口，但不伪造专家标识、部门、时间或意见。</p>
            </div>
            <span class="tag">可保存，不阻断确认</span>
          </div>
          <div class="section-body">
            <div class="two-col" style="margin-bottom:10px;">
              <div class="form-field">
                <label for="contact">联系人</label>
                <input id="contact" placeholder="通用演示数据未提供" :disabled="!isEditable">
              </div>
              <div class="form-field">
                <label for="expert-source">专家意见来源</label>
                <input id="expert-source" placeholder="由内部人员代录后填写" :disabled="!isEditable">
              </div>
            </div>
            <table aria-label="专家意见表">
              <thead>
                <tr>
                  <th style="width:16%;">专家标识</th>
                  <th style="width:14%;">部门</th>
                  <th style="width:14%;">动作</th>
                  <th>意见</th>
                  <th style="width:16%;">时间</th>
                  <th style="width:14%;">代录人</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td colspan="6">
                    <div class="empty-box">
                      <strong>暂无真实专家意见记录</strong>
                      <p>客户业务专家不直接登录；由产品/知识工程师代录后，再显示来源、脱敏标识、部门、动作、意见、时间和代录人。</p>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section">
          <div class="section-head">
            <div>
              <h2>LLM 整理与依据</h2>
              <p>Prompt P00 只整理脱敏访谈记录中明确出现的事实，输出始终是 draft；无事实引用的字段保持空。</p>
            </div>
            <div class="tag-row">
              <span class="tag">AI 辅助建议</span>
              <span class="tag mono">P00 brief_structuring</span>
            </div>
          </div>
          <div class="section-body">
            <div class="evidence-grid">
              <div class="evidence-box">
                <strong>输入记录</strong>
                <p>尚未粘贴脱敏访谈记录。可使用固定表单人工整理，不依赖 LLM 完成确认。</p>
              </div>
              <div class="evidence-box">
                <strong>AI 草稿状态</strong>
                <p>暂无可采纳草稿。生成后需要逐字段人工确认，不能自动进入报告或已确认摘要。</p>
              </div>
              <div class="evidence-box">
                <strong>事实引用</strong>
                <p>当前无 LLM 字段引用。未说明的联系人、专家意见、KPI 单位、基线和目标值保持为空。</p>
              </div>
              <div class="evidence-box">
                <strong>LLMRun 记录</strong>
                <p>暂无运行记录。发起整理后记录 task_type、PromptVersion、模型、状态、重试次数和缺失项。</p>
              </div>
            </div>
          </div>
        </section>

        <section class="section" id="review">
          <div class="section-head">
            <div>
              <h2>审核区</h2>
              <p>确认、请求补充和编辑已确认版本均需理由；当前仅展示确认前的主路径。</p>
            </div>
            <span class="tag mono">Review on submit</span>
          </div>
          <div class="section-body">
            <div class="check-grid">
              <div class="check-item"><strong>C01 通过</strong><span>业务目标非空。</span></div>
              <div class="check-item"><strong>C02 通过</strong><span>目标 KPI 名称非空。</span></div>
              <div class="check-item"><strong>C03 通过</strong><span>当前判断流程非空。</span></div>
              <div class="check-item"><strong>C04 通过</strong><span>业务责任人非空。</span></div>
              <div class="check-item"><strong>C05 通过</strong><span>判断频次非空。</span></div>
              <div class="check-item"><strong>C06 通过</strong><span>错误或低效代价非空。</span></div>
            </div>
            <div class="form-grid">
              <div class="form-field span-3">
                <label for="review-reason">人工确认理由</label>
                <textarea id="review-reason" v-model="reviewReason" :disabled="!isEditable"></textarea>
                <div class="field-note">提交后才写入 Review(action=confirm)；保存草稿和规则校验不冒充人工确认。</div>
              </div>
            </div>
            <table aria-label="ReviewHistory 审核历史" style="margin-top:12px;">
              <thead>
                <tr>
                  <th style="width:12%;">版本</th>
                  <th style="width:16%;">动作</th>
                  <th style="width:18%;">审核人</th>
                  <th style="width:18%;">时间</th>
                  <th>理由</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td colspan="5">
                    <div class="empty-box">
                      <strong>暂无 Review</strong>
                      <p>本页处于确认前主状态，不展示伪造的确认人、确认时间或审核理由。</p>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="bottom-actions">
            <button class="btn" type="button" :disabled="!isEditable">保存草稿</button>
            <button class="btn" type="button" :disabled="!isEditable">校验完整度</button>
            <button class="btn" type="button" :disabled="!isEditable">使用 LLM 整理访谈记录</button>
            <button class="btn" type="button" :disabled="!isEditable">请求补充信息</button>
            <span class="spacer"></span>
            <button class="btn" type="button" disabled>修改已确认简报</button>
            <RouterLink class="btn ghost" :to="`/projects/${projectId}/overview`">返回 P03</RouterLink>
            <RouterLink class="btn primary" :to="`/projects/${projectId}/import`" :class="{ disabled: isEditable }">确认后进入P05</RouterLink>
          </div>
        </section>
      </div>

      <aside class="right-rail">
        <section class="rail-card">
          <h3>GatePanel · 确认条件</h3>
          <div class="rail-body">
            <ul class="mini-list">
              <li><strong>最低字段完整</strong><span>业务目标、KPI、判断流程、责任人、频次和低效代价均已填写。</span></li>
              <li><strong>逻辑一致性</strong><span>目标 KPI 与当前判断流程、频次和代价描述没有明显冲突。</span></li>
              <li><strong>人工理由</strong><span>确认理由已填写；提交时写入不可变 Review。</span></li>
              <li><strong>事务边界</strong><span>版本、状态、Project.stage 和 Review 必须同事务成功。</span></li>
            </ul>
          </div>
        </section>

        <section class="rail-card">
          <h3>下一步</h3>
          <div class="rail-body">
            <div class="jump-list">
              <RouterLink :to="`/projects/${projectId}/overview`"><span>项目详情首页</span><span class="mono">P03</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/import`"><span>字段导入</span><span class="mono">P05 · locked</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/field-review`"><span>字段审核</span><span class="mono">P06 · locked</span></RouterLink>
            </div>
            <div class="impact-note">
              只有 BusinessBrief.review_status=confirmed 后，P05 才可进入。确认失败时保持 brief_in_review，不解锁下游。
            </div>
          </div>
        </section>

        <section class="rail-card">
          <h3>边界说明</h3>
          <div class="rail-body">
            <ul class="mini-list">
              <li><strong>不做客户自助</strong><span>客户专家意见由内部人员代录，客户不直接编辑本页。</span></li>
              <li><strong>不发布资产</strong><span>客户特定业务事实默认不作为通用资产。</span></li>
              <li><strong>不直接改状态</strong><span>状态只能由保存、请求补充、确认等合法动作触发。</span></li>
              <li><strong>不确认 AI 草稿</strong><span>AI 输出只能作为 draft，必须逐字段人工确认。</span></li>
            </ul>
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { inject, ref, reactive } from 'vue'

const props = defineProps<{
  context: any
  job: any
  loading: boolean
  businessRole: boolean
  projectId: string
}>()

const isEditable = ref(true)

const form = reactive({
  industry: '通用业务运营',
  businessGoal: '缩短高优先级业务事件的闭环时长',
  kpiName: '高优先级事件平均闭环时长',
  kpiUnit: '',
  kpiBaseline: '',
  kpiTarget: '',
  kpiNote: '',
  decisionFlow: '运营负责人每天根据事件等级、历史处理结果和当前资源状态调整处理优先级',
  owner: '运营负责人',
  frequency: '每日',
  action: '调整处理优先级',
  cost: '关键事件处理延迟、重复处理和资源占用增加'
})

const reviewReason = ref('业务目标、KPI、当前判断流程、责任人、频次和低效代价已完整，可作为后续字段导入与机会生成的最小业务上下文。')
</script>

<style scoped>
.state-section {
  padding-bottom: 42px;
}
.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 22px;
  margin-bottom: 14px;
}
.page-desc {
  max-width: 780px;
  margin: 0;
  color: var(--muted);
}
.page-status {
  flex: 0 0 auto;
  display: grid;
  gap: 6px;
  min-width: 320px;
  padding: 10px 12px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  font-size: 12px;
}
.page-status .row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}
.page-status span { color: var(--muted); }
.notice {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: flex-start;
  margin-bottom: 14px;
  padding: 12px 14px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 4px solid var(--accent);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.notice strong { display: block; margin-bottom: 3px; }
.notice p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
}
.layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 16px;
  align-items: start;
}
.stack { display: grid; gap: 14px; }
.section, .rail-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 16px 10px;
  border-bottom: 1px solid var(--line);
}
.section-head h2 {
  margin: 0;
  font-size: 15px;
  line-height: 1.35;
}
.section-head p {
  margin: 3px 0 0;
  color: var(--muted);
  font-size: 12px;
}
.section-body { padding: 14px 16px 16px; }
.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  align-items: center;
  justify-content: flex-end;
}
.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}
.metric-box {
  padding: 10px 11px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.metric-box span {
  display: block;
  color: var(--soft);
  font-size: 11px;
}
.metric-box strong {
  display: block;
  margin-top: 2px;
  font-size: 15px;
  line-height: 1.25;
}
.metric-box em {
  display: block;
  margin-top: 4px;
  color: var(--muted);
  font-size: 11px;
  font-style: normal;
}
.form-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}
.form-field {
  min-height: 82px;
  padding: 10px 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.form-field.span-2 { grid-column: span 2; }
.form-field.span-3 { grid-column: 1 / -1; }
.form-field label {
  display: block;
  margin-bottom: 5px;
  color: var(--soft);
  font-size: 11px;
}
.form-field input, .form-field textarea {
  width: 100%;
  color: var(--text);
  background: #ffffff;
  border: 1px solid var(--line-strong);
  border-radius: 4px;
  outline: none;
  min-height: 32px;
  padding: 6px 8px;
}
.form-field textarea {
  min-height: 74px;
  padding: 7px 8px;
}
.field-note {
  margin-top: 5px;
  color: var(--muted);
  font-size: 11px;
}
.empty-box {
  padding: 10px 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.empty-box p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
}
.empty-box strong {
  display: block;
  margin-bottom: 4px;
  color: var(--text);
  font-size: 13px;
}
table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  font-size: 12px;
}
th, td {
  padding: 9px 10px;
  text-align: left;
  vertical-align: top;
  border-bottom: 1px solid var(--line);
}
th {
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
  background: var(--surface-subtle);
}
tr:last-child td { border-bottom: 0; }
.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.evidence-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.evidence-box {
  min-height: 96px;
  padding: 10px 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.evidence-box strong {
  display: block;
  margin-bottom: 5px;
}
.evidence-box p {
  margin: 0;
  color: var(--muted);
  font-size: 12px;
}
.check-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 12px;
}
.check-item {
  min-height: 66px;
  padding: 8px 9px;
  background: #ffffff;
  border: 1px solid var(--line);
  border-radius: var(--radius);
}
.check-item strong {
  display: block;
  margin-bottom: 3px;
  font-family: var(--mono);
  font-size: 11px;
}
.check-item span {
  color: var(--muted);
  font-size: 11px;
}
.bottom-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  padding: 12px 16px;
  background: var(--surface-subtle);
  border-top: 1px solid var(--line);
  border-radius: 0 0 var(--radius) var(--radius);
}
.bottom-actions .spacer { flex: 1; }
.right-rail {
  position: sticky;
  top: calc(var(--topbar-height) + 16px);
  display: grid;
  gap: 14px;
}
.rail-card h3 {
  margin: 0;
  padding: 12px 14px 9px;
  font-size: 14px;
  border-bottom: 1px solid var(--line);
}
.rail-body { padding: 12px 14px 14px; }
.mini-list {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.mini-list li {
  padding: 8px 9px;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: 4px;
  font-size: 12px;
}
.mini-list strong {
  display: block;
  margin-bottom: 2px;
}
.impact-note {
  margin-top: 10px;
  padding: 9px 10px;
  color: var(--warning);
  background: var(--warning-soft);
  border: 1px solid var(--warning-soft);
  border-radius: var(--radius);
  font-size: 12px;
}
.jump-list {
  display: grid;
  gap: 7px;
}
.jump-list a {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 8px 9px;
  color: var(--text);
  text-decoration: none;
  background: var(--surface-subtle);
  border: 1px solid var(--line);
  border-radius: 4px;
}
a.btn.disabled {
  pointer-events: none;
  opacity: 0.5;
}
</style>