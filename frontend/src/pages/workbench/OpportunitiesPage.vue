<template>
  <div class="page-grid">
    <Card title="机会卡片列表" muted="P08 仅已确认卡片进入后续页面">
      <div class="card-list">
        <div v-for="item in filteredOpportunities" :key="item.title" class="opportunity-card">
          <div class="panel-head">
            <div>
              <h3>{{ item.title }}</h3>
              <p>{{ item.issue }}</p>
            </div>
            <span :class="['status-pill', item.status === '已确认' ? 'success' : 'warning']">{{ item.status }}</span>
          </div>
          <p>{{ item.action }}</p>
          <div class="pill-list">
            <span v-for="field in item.fields" :key="field" class="status-pill">{{ field }}</span>
          </div>
        </div>
      </div>
    </Card>
    <Card title="数量门槛" muted="standard 模式需确认 3-5 张卡片">
      <p>演示数据存在数量口径缺口，页面显示门槛但不伪造 Review 或确认数量。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import { computed } from 'vue'
import Card from '../../components/Card.vue'
import type { DemoOpportunity } from '../../types'
const props = defineProps<{ opportunities: DemoOpportunity[], businessRole: boolean }>()
const filteredOpportunities = computed(() => props.opportunities.filter(item => !props.businessRole || item.status === '已确认'))
</script>