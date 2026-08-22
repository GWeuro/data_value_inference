<template>
  <div>
    <div class="page-head">
      <div>
        <h1>项目详情首页</h1>
        <p>项目级只读总览：查看当前阶段、四个闸门、阻塞项和合法下一步。</p>
      </div>
      <div class="actions" aria-label="页面操作">
        <button class="btn" type="button" :disabled="runningInference" @click="$emit('run-inference')">刷新状态</button>
        <a class="btn" href="#gates">查看闸门</a>
      </div>
    </div>

    <div v-if="loading" class="card" style="text-align:center;padding:40px">
      <p>正在加载项目状态...</p>
    </div>

    <template v-else>
      <section class="section" aria-labelledby="project-summary-title">
        <div class="section-head">
          <div>
            <h2 id="project-summary-title">项目摘要</h2>
            <p>项目主体信息只读展示，阶段不能在本页直接修改。</p>
          </div>
          <span class="tag info">当前阶段：{{ context.stage || '-' }}</span>
        </div>
        <div class="section-body">
          <div class="summary-grid" style="grid-template-columns: 1.8fr 1.2fr 1.2fr 1.2fr 1.4fr;">
            <div class="readonly-field"><span>项目名称</span><strong>{{ context.name || '-' }}</strong></div>
            <div class="readonly-field"><span>客户脱敏标识</span><strong>{{ context.clientName || '-' }}</strong></div>
            <div class="readonly-field"><span>行业</span><strong>{{ context.industry || '-' }}</strong></div>
            <div class="readonly-field"><span>项目负责人</span><strong>{{ context.owner || '-' }}</strong></div>
            <div class="readonly-field"><span>交付模式 / 当前阶段</span><strong>{{ context.deliveryMode || '-' }} / {{ context.stage || '-' }}</strong></div>
          </div>
        </div>
      </section>

      <section class="section" id="gates" aria-labelledby="gates-title">
        <div class="section-head">
          <div>
            <h2 id="gates-title">闸门审核状态</h2>
            <p>来自后端 GATE 聚合 API。阻塞项保留恢复入口，不把候选内容展示为已确认结论。</p>
          </div>
          <span class="tag" :class="allGatesPassed ? 'confirmed' : 'draft'">{{ passedGateCount }} / {{ gates.length }} 已通过</span>
        </div>
        <div class="section-body">
          <div class="gate-grid">
            <article v-for="gate in gates" :key="gate.code" class="gate-card">
              <div class="gate-top">
                <div>
                  <span class="gate-code">{{ gate.code }}</span>
                  <h3>{{ gate.name }}</h3>
                </div>
                <span class="tag" :class="gate.passed ? 'confirmed' : 'locked'">{{ gate.passed ? '已通过' : '阻塞' }}</span>
              </div>
              <dl class="gate-detail">
                <dt>阻塞项</dt>
                <dd v-if="gate.blockers.length === 0">无</dd>
                <dd v-else>
                  <div v-for="blocker in gate.blockers" :key="`${gate.code}-${blocker.code}`">
                    <strong>{{ blocker.code }}</strong>：{{ blocker.message }}
                    <RouterLink class="btn link sm" :to="blocker.recovery">处理</RouterLink>
                  </div>
                </dd>
              </dl>
            </article>
          </div>
        </div>
      </section>

      <section class="section" id="snapshots" aria-labelledby="snapshot-title">
        <div class="section-head">
          <div>
            <h2 id="snapshot-title">数量快照</h2>
            <p>仅统计当前接口返回的数据，不补造对象数或审核数。</p>
          </div>
        </div>
        <div class="section-body">
          <div class="snapshot-grid">
            <div class="snapshot-card">
              <h3>字段</h3>
              <div class="snapshot-row"><span>总字段数</span><strong>{{ fields.length }}</strong></div>
              <div class="snapshot-row"><span>已确认</span><strong>{{ confirmedFields }}</strong></div>
              <div class="snapshot-row"><span>待审核</span><strong>{{ pendingFields }}</strong></div>
            </div>
            <div class="snapshot-card">
              <h3>机会卡片</h3>
              <div class="snapshot-row"><span>总卡片数</span><strong>{{ opportunities.length }}</strong></div>
              <div class="snapshot-row"><span>已确认</span><strong>{{ confirmedOpportunities }}</strong></div>
              <div class="snapshot-row"><span>候选/其他</span><strong>{{ pendingOpportunities }}</strong></div>
            </div>
            <div class="snapshot-card">
              <h3>当前阻塞</h3>
              <div class="snapshot-row"><span>阻塞闸门</span><strong>{{ blockedGateCount }}</strong></div>
              <div class="snapshot-row"><span>阻塞项</span><strong>{{ blockerCount }}</strong></div>
            </div>
          </div>
        </div>
      </section>

      <section style="margin-top:14px">
        <div class="next-card">
          <div>
            <h2>推荐下一步：{{ nextStep.label }}</h2>
            <p>{{ nextStep.description }}</p>
          </div>
          <RouterLink class="btn primary" :to="nextStep.path">前往</RouterLink>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Field, GateStatus, Opportunity } from '../../types'

const props = defineProps<{
  context: any
  job: any
  fields: Field[]
  opportunities: Opportunity[]
  gates: GateStatus[]
  loading: boolean
  runningInference: boolean
  businessRole: boolean
  projectId: string
}>()

defineEmits(['run-inference'])

const confirmedFields = computed(() => props.fields.filter(field => field.status === '已确认' || field.status === 'confirmed').length)
const pendingFields = computed(() => Math.max(props.fields.length - confirmedFields.value, 0))
const confirmedOpportunities = computed(() => props.opportunities.filter(item => item.status === 'confirmed' || item.status === '已确认').length)
const pendingOpportunities = computed(() => Math.max(props.opportunities.length - confirmedOpportunities.value, 0))
const passedGateCount = computed(() => props.gates.filter(gate => gate.passed).length)
const blockedGateCount = computed(() => props.gates.filter(gate => !gate.passed).length)
const blockerCount = computed(() => props.gates.reduce((sum, gate) => sum + gate.blockers.length, 0))
const allGatesPassed = computed(() => props.gates.length > 0 && passedGateCount.value === props.gates.length)

const nextStep = computed(() => {
  const blocked = props.gates.find(gate => !gate.passed)
  const recovery = blocked?.blockers[0]?.recovery
  if (recovery) {
    return {
      label: `${blocked.code} 阻塞恢复`,
      description: blocked.blockers[0].message,
      path: recovery
    }
  }
  return {
    label: '继续报告与资产回写',
    description: '当前没有后端返回的阻塞项。',
    path: `/projects/${props.projectId}/report`
  }
})
</script>
