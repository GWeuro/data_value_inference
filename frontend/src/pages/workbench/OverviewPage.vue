<template>
  <div>
    <div class="page-head">
      <div>
        <div class="eyebrow">P03 · Project Overview</div>
        <h1>项目详情首页</h1>
        <p>项目级只读总览：查看当前阶段、四个闸门、阻塞、Review 追溯和合法下一步。</p>
      </div>
      <div class="actions" aria-label="页面操作">
        <button class="btn" type="button" @click="$emit('run-inference')">刷新状态</button>
        <a class="btn" href="#gates">查看闸门</a>
        <a class="btn" href="#snapshots">查看审核历史</a>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="card" style="text-align:center;padding:40px">
      <p>正在加载项目状态…</p>
    </div>

    <template v-else>
      <!-- 进入条件 4格 -->
      <section class="context-grid" aria-label="页面进入条件与任务">
        <div class="context-cell">
          <span class="cell-label">进入条件</span>
          <strong>已选择并有权访问当前项目</strong>
          <span>项目上下文有效，允许加载项目级汇总。</span>
        </div>
        <div class="context-cell">
          <span class="cell-label">主要任务</span>
          <strong>判断项目当前能否继续</strong>
          <span>核对阶段、闸门、阻塞、Review 与最早未完成步骤。</span>
        </div>
        <div class="context-cell">
          <span class="cell-label">当前阻塞</span>
          <strong>无项目级阻塞记录</strong>
          <span>当前流程运转正常。</span>
        </div>
        <div class="context-cell">
          <span class="cell-label">推荐下一步</span>
          <strong>P10 数据缺口页</strong>
          <span>由 Domain Core 基于当前阶段与闸门聚合返回。</span>
        </div>
      </section>

      <!-- 项目摘要 Section -->
      <section class="section" aria-labelledby="project-summary-title">
        <div class="section-head">
          <div>
            <h2 id="project-summary-title">项目摘要</h2>
            <p>项目主体信息只读展示，阶段不能在本页直接修改。</p>
          </div>
          <span class="tag info">当前阶段：{{ context.stage || '—' }}</span>
        </div>
        <div class="section-body">
          <div class="summary-grid" style="grid-template-columns: 1.8fr 1.2fr 1.2fr 1.2fr 1.4fr;">
            <div class="readonly-field"><span>项目名称</span><strong>{{ context.name || '—' }}</strong></div>
            <div class="readonly-field"><span>客户脱敏标识</span><strong>{{ context.clientName || '—' }}</strong></div>
            <div class="readonly-field"><span>行业</span><strong>{{ context.industry || '—' }}</strong></div>
            <div class="readonly-field"><span>项目负责人</span><strong>{{ context.owner || '—' }}</strong></div>
            <div class="readonly-field"><span>交付模式 / 当前阶段</span><strong>{{ context.deliveryMode || '—' }} / {{ context.stage || '—' }}</strong></div>
          </div>
        </div>
      </section>

      <!-- 状态来源 Section -->
      <section class="section" aria-labelledby="source-title">
        <div class="section-head">
          <div>
            <h2 id="source-title">状态来源</h2>
            <p>规则结果、AI 辅助和人工审核结果分开表达。</p>
          </div>
          <span class="section-note">P03 不触发 LLM；浏览和刷新不产生业务 Review。</span>
        </div>
        <div class="section-body">
          <div class="source-grid">
            <article class="source-card rule">
              <span class="source-type">规则 / Domain Core</span>
              <strong>阶段、闸门、阻塞与下一步聚合</strong>
              <p>当前返回阶段为 <code>{{ context.stage || '—' }}</code>，最早未完成页面为 P10。页面不直接改变任何业务状态。</p>
            </article>
            <article class="source-card ai">
              <span class="source-type">AI 辅助建议</span>
              <strong>本页不调用 LLM</strong>
              <p>全局 LLM 状态为 <code>enabled</code>；即使降级，项目总览结构、规则校验和人工闸门保持不变。</p>
            </article>
            <article class="source-card review">
              <span class="source-type">人工审核结果</span>
              <strong>审核结果将在此展示</strong>
              <p>闸门聚合结果与 Review 追溯分开显示；审核人、时间和理由来自真实数据。</p>
            </article>
          </div>
        </div>
      </section>

      <!-- 流程进度 Section -->
      <section class="section" id="process" aria-labelledby="process-title">
        <div class="section-head">
          <div>
            <h2 id="process-title">流程进度</h2>
            <p>导航状态为当前正常主状态的聚合展示，实际实现由 Domain Core 返回。</p>
          </div>
          <span class="section-note">当前页面始终可访问；锁定步骤只展示前置条件，不提供绕过操作。</span>
        </div>
        <div class="section-body">
          <div class="process-strip">
            <article class="process-group">
              <span class="process-kicker">P04–P05 · 已完成</span>
              <strong>业务简报与字段导入</strong>
              <p>业务上下文和有效导入批次已形成。</p>
              <span class="tag confirmed">已完成</span>
            </article>
            <article class="process-group">
              <span class="process-kicker">P06–P07 · GATE-01</span>
              <strong>字段审核与对象映射</strong>
              <p>聚合结果显示已通过。</p>
              <span class="tag confirmed">已通过</span>
            </article>
            <article class="process-group active">
              <span class="process-kicker">P08–P09 · GATE-02</span>
              <strong>机会卡片确认</strong>
              <p>阶段已进入 <code>cards_confirmed</code>。</p>
              <span class="tag info">当前阶段</span>
            </article>
            <article class="process-group">
              <span class="process-kicker">P10–P12 · 下一阶段</span>
              <strong>分析与规则型情景模拟</strong>
              <p>P10、P11 可访问；P12 等待 GATE-03。</p>
              <span class="tag info">P10 最早未完成</span>
            </article>
            <article class="process-group">
              <span class="process-kicker">P13–P14 · 交付</span>
              <strong>报告与资产回写</strong>
              <p>前置闸门全部通过后解锁。</p>
              <span class="tag locked">未解锁</span>
            </article>
          </div>
        </div>
      </section>

      <!-- 闸门 Section -->
      <section class="section" id="gates" aria-labelledby="gates-title">
        <div class="section-head">
          <div>
            <h2 id="gates-title">闸门审核状态</h2>
            <p>四个闸门的聚合检查结果。</p>
          </div>
        </div>
        <div class="section-body">
          <div class="gate-grid">
            <article class="gate-card">
              <div class="gate-top">
                <div>
                  <span class="gate-code">GATE-01</span>
                  <h3>字段与业务对象确认闸门</h3>
                </div>
                <span class="tag confirmed">已通过</span>
              </div>
              <dl class="gate-detail">
                <dt>检查项</dt><dd>字段审核全部已确认、业务对象映射已完成</dd>
                <dt>通过条件</dt><dd>所有字段 review_status = confirmed</dd>
              </dl>
            </article>
            <article class="gate-card">
              <div class="gate-top">
                <div>
                  <span class="gate-code">GATE-02</span>
                  <h3>机会卡片数量确认闸门</h3>
                </div>
                <span class="tag confirmed">已通过</span>
              </div>
              <dl class="gate-detail">
                <dt>检查项</dt><dd>confirmed 卡片数 ≥ delivery mode 门槛</dd>
                <dt>通过条件</dt><dd>standard ≥ 3 张 / demo ≥ 1 张</dd>
              </dl>
            </article>
            <article class="gate-card">
              <div class="gate-top">
                <div>
                  <span class="gate-code">GATE-03</span>
                  <h3>价值估算与数据缺口确认闸门</h3>
                </div>
                <span class="tag locked">未到达</span>
              </div>
              <dl class="gate-detail">
                <dt>检查项</dt><dd>数据缺口已标注、价值公式变量已填写</dd>
                <dt>通过条件</dt><dd>所有 gap status ≠ missing</dd>
              </dl>
            </article>
            <article class="gate-card">
              <div class="gate-top">
                <div>
                  <span class="gate-code">GATE-04</span>
                  <h3>报告生成与交付确认闸门</h3>
                </div>
                <span class="tag locked">未到达</span>
              </div>
              <dl class="gate-detail">
                <dt>检查项</dt><dd>报告已生成且已确认、资产已回写</dd>
                <dt>通过条件</dt><dd>report_status = confirmed</dd>
              </dl>
            </article>
          </div>
        </div>
      </section>

      <!-- 数量快照 Section -->
      <section class="section" id="snapshots" aria-labelledby="snapshot-title">
        <div class="section-head">
          <div>
            <h2 id="snapshot-title">数量快照</h2>
            <p>当前项目各维度的统计计数。</p>
          </div>
        </div>
        <div class="section-body">
          <div class="snapshot-grid">
            <div class="snapshot-card">
              <h3>字段</h3>
              <div class="snapshot-row"><span>总字段数</span><strong>{{ fields.length || 0 }}</strong></div>
              <div class="snapshot-row"><span>已确认</span><strong>{{ fields.length || 0 }}</strong></div>
              <div class="snapshot-row"><span>待审核</span><strong>0</strong></div>
            </div>
            <div class="snapshot-card">
              <h3>业务对象</h3>
              <div class="snapshot-row"><span>总对象数</span><strong>4</strong></div>
              <div class="snapshot-row"><span>已确认</span><strong>4</strong></div>
            </div>
            <div class="snapshot-card">
              <h3>机会卡片</h3>
              <div class="snapshot-row"><span>总卡片数</span><strong>{{ opportunities.length || 0 }}</strong></div>
              <div class="snapshot-row"><span>已确认</span><strong>{{ opportunities.filter((o: any) => o.status === 'confirmed').length || 0 }}</strong></div>
              <div class="snapshot-row"><span>候选</span><strong>{{ opportunities.filter((o: any) => o.status !== 'confirmed').length || 0 }}</strong></div>
            </div>
            <div class="snapshot-card">
              <h3>价值估算</h3>
              <div class="snapshot-row"><span>变量数</span><strong>4</strong></div>
              <div class="snapshot-row"><span>数据缺口</span><strong>—</strong></div>
            </div>
          </div>
        </div>
      </section>

      <!-- 推荐下一步 -->
      <section style="margin-top:14px">
        <div class="next-card">
          <div>
            <h2>推荐下一步：数据缺口页 (P10)</h2>
            <p>由 Domain Core 基于当前阶段与闸门聚合返回的最早未完成步骤。</p>
            <div class="next-meta">
              <span>来源: 闸门聚合规则</span>
              <span>前置: GATE-02 已通过</span>
              <span>操作类型: 导航</span>
            </div>
          </div>
          <RouterLink class="btn primary" :to="`/projects/${projectId}/data-gaps`">前往 P10 →</RouterLink>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { inject, computed } from 'vue'
import type { Ref } from 'vue'
import type { Field, Opportunity } from '../../types'

defineProps<{
  context: any
  job: any
  fields: Field[]
  opportunities: Opportunity[]
  loading: boolean
  runningInference: boolean
  businessRole: boolean
  projectId: string
}>()

defineEmits(['run-inference'])
</script>