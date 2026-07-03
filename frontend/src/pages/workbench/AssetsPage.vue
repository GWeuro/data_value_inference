<template>
  <div class="page-grid">
    <Card title="资产回写" muted="P14 首版为待接入状态">
      <div class="table-wrap">
        <table>
          <thead><tr><th>资产类型</th><th>候选内容</th><th>状态</th></tr></thead>
          <tbody>
            <tr><td>字段词典</td><td>processing_duration、resource_availability</td><td>待人工确认</td></tr>
            <tr><td>机会卡片</td><td>优化高优先级业务事件处理顺序</td><td>待发布</td></tr>
            <tr><td>行业模板</td><td>通用业务运营效率诊断</td><td>待版本化</td></tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="关闭条件" muted="不能绕过资产处置闭环">
      <p>完整后端模型接入前，本页不真正关闭项目，不写 OperationAudit。</p>
    </Card>
  </div>
</template>
<script setup lang="ts">
import Card from '../../components/Card.vue'
</script>