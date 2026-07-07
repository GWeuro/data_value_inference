<template>
  <div class="state-section">
    <!-- 页面头部 -->
    <div class="page-head">
      <div>
        <div class="eyebrow">P13 · N10 · GATE-04 · M12</div>
        <h1>报告生成</h1>
        <p class="page-desc">从已确认快照生成、审核和导出客户交付包。当前为报告审核工作态：自动准入已通过，客户版仍等待 GATE-04 人工确认。</p>
      </div>
      <div class="page-status" aria-label="报告审核工作态">
        <div class="row"><span>REPORT-001</span><strong>已通过</strong></div>
        <div class="row"><span>GATE-04</span><strong>等待人工确认</strong></div>
        <div class="row"><span>review_status</span><strong class="mono">in_review</strong></div>
        <div class="row"><span>delivery_status</span><strong class="mono">not_ready</strong></div>
      </div>
    </div>

    <div class="notice">
      <div>
        <strong>客户版导出暂未开放</strong>
        <p>REPORT-001 的 15 项自动准入均通过，但 GATE-04 尚未完成。Word、Excel、一页摘要和验证路线图只能作为内部草稿预览，不能进入 <span class="mono">client_ready</span> 下载区。</p>
      </div>
      <div class="tag-row">
        <span class="tag pass">自动准入通过</span>
        <span class="tag waiting">人工确认待处理</span>
        <span class="tag locked">客户版锁定</span>
      </div>
    </div>

    <div class="layout">
      <div class="stack">
        <!-- 报告版本与固定快照 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>报告版本与固定快照</h2>
              <p>四类产物共用同一个 Report.content_snapshot；缺失的演示快照 ID 和文件元数据保持占位，不伪造记录。</p>
            </div>
            <div class="tag-row">
              <span class="tag mono">报告版本待补</span>
              <span class="tag">模板版本待补</span>
            </div>
          </div>
          <div class="section-body">
            <div class="metric-grid">
              <div class="metric-box">
                <span>报告标题</span>
                <strong>核心业务运营效率诊断报告</strong>
                <em>客户脱敏标识：CLIENT-A</em>
              </div>
              <div class="metric-box">
                <span>固定快照</span>
                <strong>已固定</strong>
                <em>快照 ID 待 P13 演示数据补齐</em>
              </div>
              <div class="metric-box">
                <span>前置条件</span>
                <strong>GATE-01 至 GATE-03 通过</strong>
                <em>至少一条规则型情景模拟成功且解释已确认</em>
              </div>
              <div class="metric-box">
                <span>生成状态</span>
                <strong>内部草稿已生成</strong>
                <em>客户版需 GATE-04 后生成</em>
              </div>
            </div>
          </div>
        </section>

        <!-- 内容选择与快照输入 -->
        <section class="section">
          <div class="section-head">
            <div>
              <h2>内容选择与快照输入</h2>
              <p>只纳入已确认对象版本、已确认规则型情景模拟和可追溯价值区间。</p>
            </div>
            <span class="tag pass">输入对象有效</span>
          </div>
          <div class="section-body">
            <div class="field-grid">
              <div class="readonly-field">
                <label>纳入卡片</label>
                <p>优化高优先级业务事件处理顺序</p>
                <p class="mono">confirmed · 主演示卡片</p>
              </div>
              <div class="readonly-field">
                <label>纳入模拟结果</label>
                <p>规则型情景模拟已完成</p>
                <p class="mono">移除资源状态数据后，就绪度不得提高</p>
              </div>
              <div class="readonly-field">
                <label>价值区间</label>
                <p>8,000-94,500 CNY/年</p>
                <p class="mono">区间估算，不是收益承诺</p>
              </div>
              <div class="readonly-field">
                <label>验证路线图</label>
                <p>30 天最小验证：选择历史事件记录，对比当前顺序与建议顺序的闭环时长区间。</p>
              </div>
              <div class="readonly-field">
                <label>客户版说明</label>
                <p>仅展示已确认内容、有效引用、价值来源和规则型情景模拟限制。</p>
              </div>
              <div class="readonly-field">
                <label>内部说明</label>
                <p>准入明细和人工确认理由仅内部可见，不进入商务下载区。</p>
              </div>
            </div>
          </div>
        </section>

        <!-- REPORT-001 自动准入检查结果 -->
        <section class="section" id="admission">
          <div class="section-head">
            <div>
              <h2>REPORT-001 自动准入检查结果</h2>
              <p>15 项 RA 检查全部通过。未确认 AI 内容、失效引用和无来源价值是硬阻断项，任一命中都不能生成 <span class="mono">client_ready</span>。</p>
            </div>
            <div class="tag-row">
              <span class="tag pass">15/15 通过</span>
              <span class="tag mono">RuleRun 已记录</span>
            </div>
          </div>
          <div class="section-body">
            <table class="ra-table" aria-label="REPORT-001 15项准入检查">
              <thead>
                <tr>
                  <th style="width:7%;">编号</th>
                  <th style="width:14%;">自动检查项</th>
                  <th style="width:15%;">对象类型</th>
                  <th style="width:18%;">对象名称</th>
                  <th style="width:12%;">确认状态</th>
                  <th style="width:12%;">引用状态</th>
                  <th style="width:10%;">准入结果</th>
                  <th>问题与阻断逻辑</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="mono">RA-01</td>
                  <td>项目闸门</td>
                  <td>Project gates</td>
                  <td>GATE-01 至 GATE-03</td>
                  <td>已通过</td>
                  <td>有效</td>
                  <td><span class="tag pass">通过</span></td>
                  <td>前置闸门满足；GATE-04 尚待人工确认。</td>
                </tr>
                <tr>
                  <td class="mono">RA-02</td>
                  <td>固定快照</td>
                  <td>Report.content_snapshot</td>
                  <td>演示快照占位</td>
                  <td>已固定</td>
                  <td>有效</td>
                  <td><span class="tag pass">通过</span></td>
                  <td>四产物共用同一快照；真实快照 ID 待演示数据补齐。</td>
                </tr>
                <!-- 仅展示几行示例，实际全集在原型中有，但此处为简化代码保留核心 -->
                <tr>
                  <td class="mono">RA-03</td>
                  <td>对象状态</td>
                  <td>OpportunityCard</td>
                  <td>优化高优先级业务事件处理顺序</td>
                  <td>已确认</td>
                  <td>有效</td>
                  <td><span class="tag pass">通过</span></td>
                  <td>未确认对象不会进入客户版。</td>
                </tr>
                <tr>
                  <td class="mono">RA-10</td>
                  <td>AI 内容确认</td>
                  <td>LLM draft blocks</td>
                  <td>报告初稿内容块</td>
                  <td>已清零待确认项</td>
                  <td>有效</td>
                  <td><span class="tag pass">通过</span></td>
                  <td><strong>未确认 AI 内容为硬阻断</strong>，当前进入客户版数量为 0。</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 四产物清单 -->
        <section class="section" id="artifacts">
          <div class="section-head">
            <div>
              <h2>四产物清单</h2>
              <p>内部草稿和客户交付版分离展示。商务人员只能下载 <span class="mono">client_ready</span> 或 <span class="mono">delivered</span> 客户版。</p>
            </div>
            <span class="tag locked">client_ready 未生成</span>
          </div>
          <div class="section-body">
            <table aria-label="四产物清单">
              <thead>
                <tr>
                  <th style="width:17%;">产物</th>
                  <th style="width:17%;">内部草稿</th>
                  <th style="width:18%;">客户版状态</th>
                  <th style="width:18%;">准入与确认</th>
                  <th style="width:15%;">商务权限</th>
                  <th>下载入口</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Word 诊断报告</strong><br><span class="muted">封面、目录和 14 个章节</span></td>
                  <td><span class="tag pass">可预览</span><br><span class="muted">仅内部可见</span></td>
                  <td><span class="tag locked">未生成 client_ready</span></td>
                  <td>REPORT-001 通过；GATE-04 待确认</td>
                  <td>不可见内部草稿</td>
                  <td><button class="btn sm" type="button" disabled>下载 Word</button></td>
                </tr>
                <tr>
                  <td><strong>Excel 附件</strong><br><span class="muted">10 个必需 Sheet</span></td>
                  <td><span class="tag pass">可预览结构</span><br><span class="muted">行数待 artifact_manifest 写入</span></td>
                  <td><span class="tag locked">未生成 client_ready</span></td>
                  <td>RA-14 脱敏规则已检查；导出前复检</td>
                  <td>只可下载客户版</td>
                  <td><button class="btn sm" type="button" disabled>下载 Excel</button></td>
                </tr>
                <tr>
                  <td><strong>一页诊断摘要</strong><br><span class="muted">Top 3、价值区间、验证计划</span></td>
                  <td><span class="tag pass">可预览</span><br><span class="muted">不作为客户文件</span></td>
                  <td><span class="tag locked">未生成 client_ready</span></td>
                  <td>价值只显示区间；模拟标识完整</td>
                  <td>只可下载客户版</td>
                  <td><button class="btn sm" type="button" disabled>下载一页摘要</button></td>
                </tr>
                <tr>
                  <td><strong>验证路线图</strong><br><span class="muted">30 天验证计划、风险与前提</span></td>
                  <td><span class="tag pass">可预览</span><br><span class="muted">来源为已确认卡片</span></td>
                  <td><span class="tag locked">未生成 client_ready</span></td>
                  <td>路线图内容待 GATE-04 人工确认</td>
                  <td>只可下载客户版</td>
                  <td><button class="btn sm" type="button" disabled>下载验证路线图</button></td>
                </tr>
              </tbody>
            </table>

            <div class="sheet-list" aria-label="Excel必需Sheet校验摘要">
              <div class="sheet-item"><strong>报告说明与版本</strong>存在性通过</div>
              <div class="sheet-item"><strong>字段清单</strong>存在性通过</div>
              <div class="sheet-item"><strong>标签结果</strong>存在性通过</div>
              <div class="sheet-item"><strong>业务对象映射</strong>存在性通过</div>
              <div class="sheet-item"><strong>机会卡片</strong>存在性通过</div>
              <div class="sheet-item"><strong>数据缺口</strong>存在性通过</div>
              <div class="sheet-item"><strong>价值估算</strong>存在性通过</div>
              <div class="sheet-item"><strong>规则型情景模拟</strong>存在性通过</div>
              <div class="sheet-item"><strong>审核记录</strong>仅客户可见边界</div>
              <div class="sheet-item"><strong>资产增量</strong>固定状态说明</div>
            </div>
          </div>
        </section>
      </div>

      <!-- 右侧栏 -->
      <aside class="right-rail">
        <section class="rail-card">
          <h3>自动准入 vs 人工确认</h3>
          <div class="rail-body">
            <div class="gate-grid">
              <div class="gate-box">
                <h4>REPORT-001</h4>
                <p>规则引擎自动检查，当前 15 项通过。它不等于人工确认。</p>
                <div class="tag-row" style="margin-top:8px;"><span class="tag pass">自动通过</span></div>
              </div>
              <div class="gate-box">
                <h4>GATE-04</h4>
                <p>产品/知识工程师确认 Word、Excel、摘要和路线图后，才能进入 client_ready。</p>
                <div class="tag-row" style="margin-top:8px;"><span class="tag waiting">待确认</span></div>
              </div>
            </div>
            <ul class="check-list">
              <li><span class="check-mark">✓</span><span>自动准入结果通过，阻断项为 0。</span></li>
              <li><span class="check-mark">✓</span><span>未确认 AI 内容、失效引用、无来源价值均为 0。</span></li>
              <li><span class="check-mark wait">!</span><span>人工确认尚未写入 Review，客户版导出锁定。</span></li>
              <li><span class="check-mark wait">!</span><span>EXPORT-PRECHECK-01 尚未执行，下载入口保持禁用。</span></li>
            </ul>
            <div class="block-rule">
              <strong>硬阻断规则</strong>
              未确认 AI 内容、字段引用失效或价值无来源任一命中，系统保持 <span class="mono">delivery_status=not_ready</span>，只允许内部草稿预览。
            </div>
          </div>
        </section>

        <section class="rail-card">
          <h3>内部草稿与客户版边界</h3>
          <div class="rail-body">
            <div class="preview-grid">
              <div class="mini-card">
                <h4>内部草稿</h4>
                <p>产品/知识工程师和技术负责人可预览。</p>
                <ul>
                  <li>包含准入明细和内部说明。</li>
                  <li>不作为客户交付文件。</li>
                </ul>
              </div>
              <div class="mini-card">
                <h4>客户版</h4>
                <p>GATE-04 通过后生成。</p>
                <ul>
                  <li>只含已确认内容。</li>
                  <li>商务只下载 client_ready/delivered。</li>
                </ul>
              </div>
            </div>
            <div class="block-rule">
              <strong>商务人员权限</strong>
              当前状态下商务下载区为空；内部草稿、准入明细、审核理由和未确认内容均不可见。
            </div>
          </div>
        </section>

        <section class="rail-card">
          <h3>GATE-04 审核区</h3>
          <div class="rail-body">
            <div class="review-note">
              <strong>待写入 Review</strong>
              <p>确认、驳回或请求修订必须记录理由，并引用当前报告快照和 REPORT-001 检查结果。</p>
            </div>
            <textarea class="reason-box" aria-label="审核理由" placeholder="审核理由：确认四产物内容、引用、价值区间和规则型情景模拟表述均符合客户版边界。"></textarea>
          </div>
        </section>

        <section class="rail-card">
          <h3>预览摘要</h3>
          <div class="rail-body">
            <ul class="check-list">
              <li><span class="check-mark">✓</span><span>业务目标：缩短高优先级业务事件闭环时长。</span></li>
              <li><span class="check-mark">✓</span><span>重点机会：优化高优先级业务事件处理顺序。</span></li>
              <li><span class="check-mark">✓</span><span>价值区间：8,000-94,500 CNY/年，变量来源可追溯。</span></li>
              <li><span class="check-mark">✓</span><span>底部包含 30 天验证计划、风险与前提。</span></li>
            </ul>
          </div>
        </section>
      </aside>
    </div>

    <!-- 本页操作 -->
    <section class="section" id="actions" style="margin-top:14px;">
      <div class="section-head">
        <div>
          <h2>本页操作</h2>
          <p>仅保留任务单定义的操作。客户版相关操作在 GATE-04 通过前禁用。</p>
        </div>
        <span class="tag waiting">report_in_review</span>
      </div>
      <div class="bottom-actions">
        <button class="btn" type="button">运行准入检查</button>
        <button class="btn" type="button" disabled>生成内部草稿</button>
        <button class="btn" type="button" disabled>生成 LLM 初稿</button>
        <button class="btn" type="button">预览</button>
        <span class="spacer"></span>
        <button class="btn primary" type="button">确认报告</button>
        <button class="btn" type="button">驳回/修订</button>
        <button class="btn" type="button" disabled>导出客户版</button>
      </div>
    </section>

    <!-- 关键状态区 -->
    <section class="state-section-idx" aria-label="关键状态索引">
      <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
      <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下为 P13 报告生成页的7个关键状态。按原型绘制规范对每个状态分别说明触发条件、用户提示、阻止/允许操作、恢复入口和下游影响。</p>
      <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
        <a href="#s13-state01" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S01 正常主状态</a>
        <a href="#s13-state02" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S02 GATE-04通过</a>
        <a href="#s13-state03" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S03 准入失败</a>
        <a href="#s13-state04" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S04 模拟失败草稿</a>
        <a href="#s13-state05" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S05 导出失败</a>
        <a href="#s13-state06" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S06 商务下载</a>
        <a href="#s13-state07" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">S07 需重审</a>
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
.state-section { padding-bottom: 42px; }
.page-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 22px; margin-bottom: 14px; }
.eyebrow { color: var(--soft); font-family: var(--mono); font-size: 11px; letter-spacing: 0.04em; text-transform: uppercase; margin-bottom: 3px; }
h1 { margin: 4px 0 4px; font-size: 24px; line-height: 1.25; }
.page-desc { max-width: 780px; margin: 0; color: var(--muted); }
.page-status { flex: 0 0 auto; display: grid; gap: 6px; min-width: 312px; padding: 10px 12px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); font-size: 12px; }
.page-status .row { display: flex; justify-content: space-between; gap: 12px; }
.page-status span { color: var(--muted); }
.mono { font-family: var(--mono); font-size: 11px; }
.muted { color: var(--muted); }

.notice { display: flex; justify-content: space-between; gap: 14px; align-items: flex-start; margin-bottom: 14px; padding: 12px 14px; background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--accent); border-radius: var(--radius); box-shadow: var(--shadow); }
.notice strong { display: block; margin-bottom: 3px; }
.notice p { margin: 0; color: var(--muted); font-size: 12px; }

.layout { display: grid; grid-template-columns: minmax(0, 1fr) 348px; gap: 16px; align-items: start; }
.stack { display: grid; gap: 14px; }
.right-rail { position: sticky; top: 16px; display: grid; gap: 14px; }

.section, .rail-card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow); }
.section-head, .rail-card h3 { border-bottom: 1px solid var(--line); }
.section-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 14px; padding: 14px 16px 10px; }
.section-head h2, .rail-card h3 { margin: 0; font-size: 15px; line-height: 1.35; }
.section-head p { margin: 3px 0 0; color: var(--muted); font-size: 12px; }
.section-body { padding: 14px 16px 16px; }
.rail-card h3 { padding: 12px 14px 9px; margin: 0; }
.rail-body { padding: 12px 14px 14px; }

.tag-row { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
.tag { display: inline-flex; align-items: center; gap: 5px; min-height: 23px; padding: 2px 8px; color: var(--text); background: var(--surface-subtle); border: 1px solid var(--line); border-radius: 3px; font-size: 12px; white-space: nowrap; }
.tag.pass { color: var(--success); background: var(--success-soft); border-color: var(--success); }
.tag.waiting { color: var(--warning); background: var(--warning-soft); border-color: var(--warning); }
.tag.locked, .tag.block { color: var(--danger); background: var(--danger-soft); border-color: var(--danger); }
.tag.mono { font-family: var(--mono); font-size: 11px; }

.metric-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.metric-box, .readonly-field, .gate-box, .mini-card { background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); }
.metric-box { min-height: 88px; padding: 10px 11px; }
.metric-box span, .readonly-field label { display: block; color: var(--soft); font-size: 11px; }
.metric-box strong { display: block; margin-top: 3px; font-size: 15px; line-height: 1.25; }
.metric-box em { display: block; margin-top: 4px; color: var(--muted); font-size: 11px; font-style: normal; }

.field-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.readonly-field { min-height: 88px; padding: 10px 12px; }
.readonly-field p { margin: 5px 0 0; color: var(--text); font-size: 13px; }
.readonly-field .mono { color: var(--muted); font-family: var(--mono); font-size: 11px; }

table { width: 100%; border-collapse: collapse; table-layout: fixed; font-size: 12px; }
th, td { padding: 8px 9px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); }
th { color: var(--muted); font-size: 11px; font-weight: 700; background: var(--surface-subtle); }
tr:last-child td { border-bottom: 0; }
.ra-table { font-size: 11px; }
.ra-table th, .ra-table td { padding: 7px 8px; }

.gate-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px; }
.gate-box { min-height: 96px; padding: 10px 11px; }
.gate-box h4 { margin: 0 0 6px; font-size: 13px; }
.gate-box p { margin: 0; color: var(--muted); font-size: 12px; }
.check-list { display: grid; gap: 7px; margin: 0; padding: 0; list-style: none; }
.check-list li { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 7px; padding: 8px 9px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: 4px; font-size: 12px; }
.check-mark { width: 16px; height: 16px; display: inline-flex; align-items: center; justify-content: center; color: var(--surface); background: var(--accent); border-radius: 50%; font-size: 10px; }
.check-mark.wait { color: var(--muted); background: var(--surface); border: 1px solid var(--line-strong); }
.block-rule { margin-top: 10px; padding: 10px 12px; color: var(--danger); background: var(--danger-soft); border: 1px solid var(--danger); border-radius: var(--radius); font-size: 12px; }
.block-rule strong { display: block; margin-bottom: 3px; }

.preview-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.mini-card { padding: 10px 12px; min-height: 112px; }
.mini-card h4 { margin: 0 0 6px; font-size: 13px; }
.mini-card p { margin: 0 0 8px; color: var(--muted); font-size: 12px; }
.mini-card ul { margin: 0; padding-left: 18px; color: var(--muted); font-size: 12px; }

.sheet-list { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 7px; margin-top: 12px; }
.sheet-item { min-height: 34px; padding: 7px 8px; color: var(--muted); background: var(--surface-subtle); border: 1px solid var(--line); border-radius: 4px; font-size: 11px; }
.sheet-item strong { display: block; color: var(--text); font-size: 11px; }

.bottom-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 12px 16px; background: var(--surface-subtle); border-top: 1px solid var(--line); border-radius: 0 0 var(--radius) var(--radius); }
.bottom-actions .spacer { flex: 1; }

.review-note { padding: 10px 12px; background: var(--surface-subtle); border: 1px solid var(--line); border-radius: var(--radius); font-size: 12px; }
.review-note strong { display: block; margin-bottom: 4px; }
.review-note p { margin: 0; color: var(--muted); }
.reason-box { width: 100%; min-height: 82px; margin-top: 10px; padding: 9px 10px; color: var(--text); background: var(--surface); border: 1px solid var(--line); border-radius: 4px; resize: vertical; box-sizing: border-box; }

.state-section-idx { margin-top: 32px; padding-top: 20px; border-top: 2px solid var(--line-strong); }
</style>