<template>
  <div class="state-section">
    <div class="page-head">
      <div>
        <div class="eyebrow">P09 · N07 · GATE-02</div>
        <h1>机会卡片详情 — 优化高优先级业务事件处理顺序</h1>
        <p class="page-desc">用于查看单张业务机会卡片的完整内容、字段与对象引用、候选因果假设、下一步验证、生成依据和 Review 记录。当前为已确认主状态，全部业务字段只读。</p>
      </div>
      <div class="head-links">
        <a class="link-btn sm" href="#review-history">审核历史</a>
        <a class="link-btn sm" href="#evidence">生成依据</a>
        <a class="link-btn sm" href="#actions">操作栏</a>
        <RouterLink class="btn sm primary" :to="`/projects/${projectId}/opportunities`" style="margin-left: 8px;">返回 P08</RouterLink>
      </div>
    </div>

    <div class="notice">
      <div>
        <strong>访问上下文与前置条件</strong>
        <p>入口来源：P08 机会卡片列表“打开详情”。当前项目内卡片已选中，GATE-01 已通过，CARD-001 最低结构校验通过。客户业务专家意见由产品/知识工程师代录，相关候选内容标记为“仅内部可见”。</p>
      </div>
      <span class="tag confirmed">readonly · confirmed</span>
    </div>

    <div class="layout">
      <!-- 主内容区 -->
      <div class="stack">
        <!-- 卡片状态与评分 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>卡片状态与评分</h2>
              <p>评分只读展示，用于排序和解释，不能替代人工确认。价值仅展示区间。</p>
            </div>
            <div class="tag-row">
              <span class="tag confirmed">已确认 · confirmed</span>
              <span class="tag mono">Version v1 · current</span>
              <span class="tag">仅内部审核页</span>
            </div>
          </div>
          <div class="section-body">
            <div class="kpi-grid">
              <div class="score-box">
                <span>就绪度评分</span>
                <strong>72-80 / 100</strong>
                <em>演示评分，只读</em>
              </div>
              <div class="score-box">
                <span>价值区间</span>
                <strong>8,000-94,500 CNY/年</strong>
                <em>区间估算，不是收益承诺</em>
              </div>
              <div class="score-box">
                <span>复杂度评分</span>
                <strong>中</strong>
                <em>资源状态仍需补齐</em>
              </div>
              <div class="score-box">
                <span>可信度评分</span>
                <strong>中-高</strong>
                <em>专家确认，待历史回测</em>
              </div>
            </div>
          </div>
        </section>

        <!-- GATE-02 闸门面板 -->
        <section class="section" id="gate">
          <div class="section-head">
            <div>
              <h2>GATE-02 闸门面板</h2>
              <p>机会卡片满足 CARD-001，并已由产品/知识工程师人工确认。</p>
            </div>
            <div class="tag-row">
              <span class="tag confirmed">GATE-02 已通过</span>
              <span class="tag mono">CARD-001 · passed</span>
            </div>
          </div>
          <div class="section-body">
            <div class="gate-summary">
              <div class="gate-card">
                <h3>确认记录</h3>
                <p>通用演示数据只提供“已确认”状态，未提供确认人、确认时间、理由或 Review 明细；本页不补造。</p>
              </div>
              <div class="gate-card">
                <h3>下一步</h3>
                <p>已确认卡片进入 P10 数据缺口、P11 价值估算、候选因果假设和报告候选集；修改后需重新审核受影响对象。</p>
              </div>
            </div>
            <div class="condition-grid">
              <div class="condition"><strong>C01 通过</strong><span>业务动作明确：按风险、历史处理结果和资源可用性调整处理顺序。</span></div>
              <div class="condition"><strong>C02 通过</strong><span>KPI 明确：高优先级事件平均闭环时长。</span></div>
              <div class="condition"><strong>C03 通过</strong><span>至少 2 个有效确认字段引用：event_type、action_result、processing_duration。</span></div>
              <div class="condition"><strong>C04 通过</strong><span>已有、部分可用和缺失数据均有方向。</span></div>
              <div class="condition"><strong>C05 通过</strong><span>责任人明确：运营负责人。</span></div>
              <div class="condition"><strong>C06 通过</strong><span>价值依据为区间估算，并保留变量来源。</span></div>
              <div class="condition"><strong>C07 通过</strong><span>验证状态为专家确认，下一步验证方法非空。</span></div>
              <div class="condition"><strong>C08 通过</strong><span>版本属于当前项目，未标记 needs_revalidation。</span></div>
            </div>
          </div>
        </section>

        <!-- 基本信息区 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>基本信息区</h2>
              <p>已确认卡片默认只读；编辑已确认版本前必须先查看右侧 ImpactPreview。</p>
            </div>
            <span class="tag">readonly fields</span>
          </div>
          <div class="section-body">
            <div class="field-grid">
              <div class="readonly-field span-2">
                <label>标题</label>
                <p>优化高优先级业务事件处理顺序</p>
                <p class="mono">OpportunityCard.card_id = OPC-001 · review_status = confirmed</p>
              </div>
              <div class="readonly-field">
                <label>业务问题</label>
                <p>当前优先级主要依赖事件等级，缺少历史处理效果和资源状态的联合判断。</p>
              </div>
              <div class="readonly-field">
                <label>当前决策方式</label>
                <p>运营负责人每日人工查看事件列表并调整顺序。</p>
              </div>
              <div class="readonly-field">
                <label>业务负责人</label>
                <p>运营负责人</p>
              </div>
              <div class="readonly-field">
                <label>当前角色</label>
                <p>产品/知识工程师；客户业务专家意见由其代录。</p>
              </div>
            </div>
          </div>
        </section>

        <!-- 业务动作、目标 KPI 与价值类型 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>业务动作、目标 KPI 与价值类型</h2>
              <p>价值只能输出区间，变量来源和确认状态可追溯。</p>
            </div>
            <span class="tag confirmed">可进入 P10 / P11</span>
          </div>
          <div class="section-body">
            <div class="field-grid three">
              <div class="readonly-field">
                <label>业务动作</label>
                <p>按风险、历史处理结果和资源可用性调整处理顺序。</p>
              </div>
              <div class="readonly-field">
                <label>目标 KPI</label>
                <p>高优先级事件平均闭环时长。</p>
              </div>
              <div class="readonly-field">
                <label>价值类型</label>
                <p>提效、避险。</p>
              </div>
              <div class="readonly-field">
                <label>价值区间</label>
                <p>8,000-94,500 CNY/年。</p>
                <p class="mono">V_lower / V_upper 来自通用演示数据协议</p>
              </div>
              <div class="readonly-field">
                <label>价值假设</label>
                <p>DELTA_P 仍需通过后续验证校准；当前区间不是收益承诺。</p>
              </div>
              <div class="readonly-field">
                <label>缺口方向</label>
                <p>资源可用性为部分可用；事件根因编码缺失。</p>
              </div>
            </div>
          </div>
        </section>

        <!-- 字段引用表 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>字段引用表</h2>
              <p>字段引用必须来自当前项目；只有有效确认引用计入 CARD-001 C03。</p>
            </div>
            <span class="tag mono">5 refs · 3 counted</span>
          </div>
          <div class="section-body" style="overflow-x:auto;">
            <table>
              <thead>
                <tr>
                  <th style="width:20%;">字段名</th>
                  <th style="width:18%;">来源系统</th>
                  <th style="width:18%;">确认状态</th>
                  <th>用途</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="mono">event_type</td>
                  <td>SRC-02 事件记录系统</td>
                  <td><span class="tag confirmed">已确认</span></td>
                  <td>识别业务事件类型，计入 C03 有效引用。</td>
                </tr>
                <tr>
                  <td class="mono">priority_level</td>
                  <td>SRC-02 事件记录系统</td>
                  <td><span class="tag warning">候选</span></td>
                  <td>反映当前优先级；不单独作为确认引用计数，需在 P06/P07 完成确认后计入。</td>
                </tr>
                <tr>
                  <td class="mono">action_result</td>
                  <td>SRC-03 处理工单系统</td>
                  <td><span class="tag confirmed">已确认</span></td>
                  <td>支撑历史处理效果判断，计入 C03 有效引用。</td>
                </tr>
                <tr>
                  <td class="mono">processing_duration</td>
                  <td>SRC-03 处理工单系统</td>
                  <td><span class="tag confirmed">已确认</span></td>
                  <td>支撑目标 KPI“平均闭环时长”，计入 C03 有效引用。</td>
                </tr>
                <tr>
                  <td class="mono">resource_availability</td>
                  <td>SRC-05 资源状态数据</td>
                  <td><span class="tag warning">部分可用</span></td>
                  <td>用于判断资源约束；当前作为数据缺口方向进入 P10。</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 业务对象引用表 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>业务对象引用表</h2>
              <p>对象引用由字段和对象映射支撑，页面只读展示，不在 P09 直接改对象状态。</p>
            </div>
            <span class="tag mono">Object refs</span>
          </div>
          <div class="section-body" style="overflow-x:auto;">
            <table>
              <thead>
                <tr>
                  <th style="width:22%;">对象</th>
                  <th style="width:34%;">关系</th>
                  <th>支撑字段</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>业务事件</td>
                  <td>触发处理动作，并参与优先级排序</td>
                  <td class="mono">event_id, event_time, event_type, priority_level</td>
                </tr>
                <tr>
                  <td>处理动作</td>
                  <td>记录处理结果和闭环时长</td>
                  <td class="mono">action_type, action_result, processing_duration</td>
                </tr>
                <tr>
                  <td>资源状态</td>
                  <td>约束可执行顺序和处理节奏</td>
                  <td class="mono">resource_availability</td>
                </tr>
                <tr>
                  <td>结果评价</td>
                  <td>用于观察动作质量和价值估算假设</td>
                  <td class="mono">feedback_score, cost_amount</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 候选因果假设 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>候选因果假设与数据缺口方向</h2>
              <p>候选假设仅内部可见；验证状态必须按五级路径标注，不能写成已证明因果。</p>
            </div>
            <div class="tag-row">
              <span class="tag warning">仅内部可见</span>
              <span class="tag">当前：专家确认</span>
            </div>
          </div>
          <div class="section-body">
            <div class="readonly-field" style="min-height:auto;margin-bottom:10px;">
              <label>缺口方向</label>
              <p>已有事件类型、处理结果和闭环时长；资源可用性为部分可用；事件根因编码缺失。下一步在 P10 补齐资源状态更新频率和责任人。</p>
            </div>
            <div class="hypothesis-list">
              <div class="hypothesis">
                <div class="tag-row">
                  <span class="tag">假设 H-01</span>
                  <span class="tag">来源：业务简报 + AI 辅助建议</span>
                  <span class="tag confirmed">专家确认</span>
                </div>
                <p>当前处理顺序忽略资源可用性，可能导致长闭环时段被重复处理占用，从而拉长高优先级事件平均闭环时长。</p>
              </div>
              <div class="hypothesis">
                <div class="tag-row">
                  <span class="tag">假设 H-02</span>
                  <span class="tag">来源：规则候选</span>
                  <span class="tag warning">候选</span>
                </div>
                <p>历史处理结果较差的事件类型，可能需要更早进入人工复核队列，避免后续补救成本上升。</p>
              </div>
            </div>
            <div class="stage-line">
              <div class="stage">候选</div>
              <div class="stage active">专家确认</div>
              <div class="stage">历史回测</div>
              <div class="stage">试点验证</div>
              <div class="stage">生产验证</div>
            </div>
          </div>
        </section>

        <!-- 下一步最小验证 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>下一步最小验证</h2>
              <p>验证方法可见，但当前页面不执行规则型情景模拟。</p>
            </div>
            <span class="tag mono">next_validation_step</span>
          </div>
          <div class="section-body">
            <div class="field-grid">
              <div class="readonly-field span-2">
                <label>下一步最小验证方法</label>
                <p>选择一段历史事件记录，对比当前顺序与建议顺序的闭环时长区间。</p>
              </div>
              <div class="readonly-field">
                <label>验证计划</label>
                <p>使用已确认事件、处理结果和闭环时长字段；资源状态作为部分可用缺口单独标注。</p>
              </div>
              <div class="readonly-field">
                <label>恢复入口</label>
                <p>进入 P10 补齐数据缺口，进入 P11 校准价值区间和候选假设。</p>
              </div>
            </div>
          </div>
        </section>

        <!-- 审核历史 -->
        <section class="section" id="review-history">
          <div class="section-head">
            <div>
              <h2>ReviewHistory 审核历史</h2>
              <p>所有人工判断动作必须保留版本、动作、审核人、时间和理由。通用演示数据未提供明细时显示空态。</p>
            </div>
            <span class="tag mono">immutable Review</span>
          </div>
          <div class="section-body" style="overflow-x:auto;">
            <table>
              <thead>
                <tr>
                  <th style="width:12%;">版本</th>
                  <th style="width:18%;">动作</th>
                  <th style="width:18%;">审核人</th>
                  <th style="width:20%;">时间</th>
                  <th>理由</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td colspan="5">
                    <div style="padding:20px;text-align:center;color:var(--muted);font-size:13px;">
                      <strong>暂无可展示的 Review 明细</strong>
                      <p style="margin-top:4px;">协议未提供审核人、动作、理由和时间；确认动作将在真实提交后由 Domain Core 写入不可变 Review。</p>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 生成依据与底部操作区 -->
        <section class="section" id="evidence">
          <div class="section-head">
            <div>
              <h2>EvidencePanel 生成依据</h2>
              <p>展示规则和 LLM 候选来源；AI 只能提供辅助建议，不能确认卡片。</p>
            </div>
            <span class="tag warning">AI 辅助建议</span>
          </div>
          <div class="section-body">
            <div class="evidence-grid">
              <div class="evidence-box">
                <strong>规则命中</strong>
                <p class="mono">CARD-001-minimum-admission · rule_version=2026-06-15</p>
                <p>最低条件逐项通过；priority_level 和 resource_availability 不作为单独确认引用计数。</p>
              </div>
              <div class="evidence-box">
                <strong>LLM 来源</strong>
                <p class="mono">Prompt: 01-主控提示词 · input_version=brief_v1, field_review_v1, object_map_v1</p>
                <p>输出为候选解释和假设草案，人工审核后才可进入已确认卡片。</p>
              </div>
              <div class="evidence-box">
                <strong>字段证据</strong>
                <p class="mono">SRC-02, SRC-03, SRC-05</p>
                <p>事件记录、处理工单和资源状态共同支撑卡片；资源状态仍标注部分可用。</p>
              </div>
              <div class="evidence-box">
                <strong>运行记录</strong>
                <p class="mono">GenerationRun GR-OPC-001 · RuleRun RR-CARD-001</p>
                <p>生成依据可追溯；确认动作写入 Review，规则运行写入 RuleRun。</p>
              </div>
            </div>
          </div>
          <div class="bottom-actions" id="actions">
            <button class="btn" type="button" disabled>保存草稿</button>
            <button class="btn" type="button">校验最低条件</button>
            <button class="btn" type="button" disabled>确认卡片</button>
            <button class="btn" type="button" disabled>驳回</button>
            <span class="spacer"></span>
            <button class="btn" type="button">编辑已确认版本</button>
            <button class="btn" type="button">请求补充信息</button>
            <button class="btn" type="button">合并至其他卡片</button>
            <button class="btn" type="button">拆分卡片</button>
            <button class="btn" type="button">查看生成依据</button>
            <button class="btn" type="button">回滚</button>
            <button class="btn primary" type="button">标记为模板</button>
          </div>
        </section>
      </div>

      <!-- 右侧栏 -->
      <aside class="right-rail">
        <section class="rail-card">
          <h3>ImpactPreview · 修改已确认前</h3>
          <div class="rail-body">
            <ul class="mini-list">
              <li><strong>受影响对象</strong><span>数据缺口需求、候选因果假设、价值估算、规则型情景模拟、报告片段。</span></li>
              <li><strong>受影响报告</strong><span>P13 中引用本卡片的问题、动作、KPI、价值区间和验证路线图需重新确认。</span></li>
              <li><strong>重审步骤</strong><span>P10 数据缺口 -> P11 价值估算 -> P12 情景模拟 -> P13 报告准入。</span></li>
            </ul>
            <div class="impact-note">
              修改已确认卡片后，新版本进入 in_review；原 confirmed 版本保留，受影响下游对象标记 needs_revalidation。
            </div>
          </div>
        </section>

        <section class="rail-card">
          <h3>确认后下一步</h3>
          <div class="rail-body">
            <div class="jump-list">
              <RouterLink :to="`/projects/${projectId}/opportunities`"><span>返回卡片列表</span><span class="mono">P08</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/data-gaps`"><span>数据缺口</span><span class="mono">P10</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/valuation`"><span>价值估算</span><span class="mono">P11</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/field-review`"><span>相关字段</span><span class="mono">P06</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/objects`"><span>相关对象</span><span class="mono">P07</span></RouterLink>
              <RouterLink :to="`/projects/${projectId}/report`"><span>报告预览</span><span class="mono">P13</span></RouterLink>
            </div>
          </div>
        </section>

        <section class="rail-card">
          <h3>只读边界</h3>
          <div class="rail-body">
            <ul class="mini-list">
              <li><strong>不能直接改状态</strong><span>状态只通过合法 Review 动作变化，不提供状态下拉。</span></li>
              <li><strong>不能跳过闸门</strong><span>不提供强制覆盖、忽略错误继续或直接设为已确认。</span></li>
              <li><strong>不能输出单点价值</strong><span>仅展示 8,000-94,500 CNY/年区间和来源。</span></li>
            </ul>
          </div>
        </section>
      </aside>
    </div>

    <!-- 关键状态区 -->
    <section style="margin-top:32px;padding-top:20px;border-top:2px solid var(--line-strong)" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">机会卡片详情页关键状态补全。以下状态追加在主状态之后，沿用 P09 页面结构和组件边界。</p>

      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#state-minimum-failed" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S01 卡片最低条件失败</a>
        <a href="#state-in-review" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S02 卡片审核中</a>
        <a href="#state-rejected" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S03 已驳回卡片</a>
        <a href="#state-business-readonly" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S04 商务只读</a>
        <a href="#state-needs-revalidation" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S05 需重审</a>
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
.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 22px;
  margin-bottom: 14px;
}
.eyebrow {
  color: var(--soft);
  font-family: var(--mono);
  font-size: 11px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
h1 {
  margin: 4px 0 4px;
  font-size: 24px;
  line-height: 1.25;
  letter-spacing: 0;
}
.page-desc {
  max-width: 760px;
  margin: 0;
  color: var(--muted);
}
.head-links {
  display: flex;
  gap: 8px;
  align-items: center;
  padding-top: 4px;
  white-space: nowrap;
}
.link-btn {
  color: var(--accent);
  text-decoration: none;
}
.link-btn:hover { text-decoration: underline; }

.notice {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  margin-bottom: 14px;
  padding: 12px 14px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 4px solid var(--accent);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.notice strong { display: block; margin-bottom: 3px; font-size: 13px; }
.notice p { margin: 0; color: var(--muted); font-size: 12px; }

.layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 336px;
  gap: 16px;
  align-items: start;
}
.stack { display: grid; gap: 14px; }

.section {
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
.section-head h2 { margin: 0; font-size: 15px; line-height: 1.35; }
.section-head p { margin: 3px 0 0; color: var(--muted); font-size: 12px; }
.section-body { padding: 14px 16px 16px; }

.tag-row { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
.tag {
  display: inline-flex; align-items: center; gap: 5px; min-height: 23px; padding: 2px 8px;
  color: var(--text); background: var(--surface-subtle); border: 1px solid var(--line);
  border-radius: 3px; font-size: 11px; white-space: nowrap; font-weight: 600;
}
.tag.confirmed { color: var(--success); background: var(--success-soft); border-color: #c8ddd0; }
.tag.warning { color: var(--warning); background: var(--warning-soft); border-color: #d5c9ae; }
.tag.mono { font-family: var(--mono); }

.kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.score-box { padding: 10px 11px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.score-box span { display: block; color: var(--soft); font-size: 11px; }
.score-box strong { display: block; margin-top: 2px; font-size: 15px; line-height: 1.25; }
.score-box em { display: block; margin-top: 4px; color: var(--muted); font-size: 11px; font-style: normal; }

.gate-summary { display: grid; grid-template-columns: 1.1fr 1fr; gap: 12px; margin-bottom: 12px; }
.gate-card { padding: 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.gate-card h3 { margin: 0 0 6px; font-size: 13px; }
.gate-card p { margin: 0; color: var(--muted); font-size: 12px; }

.condition-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
.condition { min-height: 72px; padding: 8px 9px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); }
.condition strong { display: block; margin-bottom: 3px; font-family: var(--mono); font-size: 11px; }
.condition span { color: var(--muted); font-size: 11px; }

.block-rule {
  margin-top: 12px; padding: 10px 12px; color: var(--danger); background: var(--danger-soft);
  border: 1px solid #ddc5c5; border-radius: var(--radius); font-size: 12px;
}
.block-rule strong { display: block; margin-bottom: 3px; font-size: 13px; }

.field-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.field-grid.three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.readonly-field {
  min-height: 84px; padding: 10px 12px; background: var(--surface-subtle);
  border: 1px solid var(--line); border-radius: var(--radius);
}
.readonly-field.span-2 { grid-column: span 2; }
.readonly-field label { display: block; margin-bottom: 5px; color: var(--soft); font-size: 11px; }
.readonly-field p { margin: 0; color: var(--text); font-size: 13px; }
.readonly-field .mono { color: var(--muted); font-family: var(--mono); font-size: 11px; margin-top: 4px; }

table { width: 100%; border-collapse: collapse; table-layout: fixed; font-size: 12px; }
th, td { padding: 9px 10px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); }
th { color: var(--muted); font-size: 11px; font-weight: 700; background: var(--surface-subtle); }
tr:last-child td { border-bottom: 0; }
.mono { font-family: var(--mono); font-size: 11px; }

.hypothesis-list { display: grid; gap: 9px; }
.hypothesis { padding: 10px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.hypothesis p { margin: 8px 0 0; font-size: 12px; }
.stage-line { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; margin: 10px 0 0; }
.stage {
  min-height: 34px; padding: 6px 7px; color: var(--muted); background: #f5f5f5;
  border: 1px solid var(--line); border-radius: 3px; font-size: 11px; text-align: center;
}
.stage.active { color: var(--text); background: var(--accent-soft); border-color: var(--accent); font-weight: 700; }

.evidence-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.evidence-box { padding: 10px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.evidence-box strong { display: block; margin-bottom: 5px; font-size: 12px; }
.evidence-box p { margin: 0; color: var(--muted); font-size: 12px; }
.evidence-box .mono { margin-bottom: 4px; }

.bottom-actions {
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  padding: 12px 16px; background: var(--surface-subtle);
  border-top: 1px solid var(--line); border-radius: 0 0 var(--radius) var(--radius);
}
.bottom-actions .spacer { flex: 1; }

.right-rail { position: sticky; top: 16px; display: grid; gap: 14px; }
.rail-card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); }
.rail-card h3 { margin: 0; padding: 12px 14px 9px; font-size: 14px; border-bottom: 1px solid var(--line); }
.rail-body { padding: 12px 14px 14px; }
.mini-list { display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }
.mini-list li { padding: 8px 9px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: 4px; font-size: 12px; }
.mini-list strong { display: block; margin-bottom: 2px; }
.impact-note { margin-top: 10px; padding: 9px 10px; color: var(--warning); background: var(--warning-soft); border: 1px solid #d5c9ae; border-radius: var(--radius); font-size: 12px; }
.jump-list { display: grid; gap: 7px; }
.jump-list a {
  display: flex; justify-content: space-between; gap: 10px; padding: 8px 9px;
  color: var(--text); text-decoration: none; background: var(--surface-subtle);
  border: 1px solid var(--line); border-radius: 4px; font-size: 12px;
}
.jump-list a:hover { background: #eef0f3; }

@media (max-width: 1000px) {
  .layout { grid-template-columns: 1fr; }
  .right-rail { position: static; }
}
</style>