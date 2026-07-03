<template>
  <div class="page-grid">
    <Card title="业务对象映射" muted="P07 字段到业务对象的中间层">
      <div class="table-wrap">
        <table>
          <thead><tr><th>对象</th><th>支撑字段</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="row in businessObjects" :key="row.object">
              <td>{{ row.object }}</td><td>{{ row.fields }}</td>
              <td><span :class="['status-pill', tagClass(row.status)]">{{ row.status }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="映射边界" muted="首版不新增对象模型表">
      <p>本页展示演示映射关系，后续由 Domain Core 根据字段审核结果生成并写入项目模型。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import Card from '../../components/Card.vue'
import { businessObjects } from '../../data/demoProject'
function tagClass(status: string) {
  if (['已确认'].includes(status)) return 'success'
  if (['候选'].includes(status)) return 'warning'
  return ''
}
</script>