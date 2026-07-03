<template>
  <div class="page-grid">
    <Card title="规则型情景模拟" muted="P12 不能表述为统计因果结论">
      <div class="table-wrap">
        <table>
          <thead><tr><th>项目</th><th>基线</th><th>情景</th></tr></thead>
          <tbody>
            <tr><td>数据变化</td><td>使用事件、处理结果和资源状态</td><td>移除资源状态数据</td></tr>
            <tr><td>规则结果</td><td>缺口状态包含 partial</td><td>资源状态需求变为 missing</td></tr>
            <tr><td>就绪度</td><td>保持当前区间</td><td>不得提高</td></tr>
            <tr><td>价值区间</td><td>使用当前区间</td><td>重新计算并缩小或降低</td></tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="审计提示" muted="模拟结果仅用于验证假设">
      <p>本页不调用 LLM，不写 Review，不修改机会卡片确认状态。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import Card from '../../components/Card.vue'
</script>