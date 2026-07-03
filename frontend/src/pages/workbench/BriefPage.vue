<template>
  <div class="page-grid">
    <Card title="业务简报" muted="P04 使用演示数据，后续接 Project Brief API">
      <div class="table-wrap">
        <table>
          <thead><tr><th>字段</th><th>内容</th></tr></thead>
          <tbody>
            <tr><td>业务目标</td><td>{{ demoProject.goal }}</td></tr>
            <tr><td>目标 KPI</td><td>{{ demoProject.kpi }}</td></tr>
            <tr><td>当前判断流程</td><td>{{ demoProject.process }}</td></tr>
            <tr><td>判断频次</td><td>{{ demoProject.decisionFrequency }}</td></tr>
            <tr><td>错误或低效代价</td><td>{{ demoProject.costOfError }}</td></tr>
          </tbody>
        </table>
      </div>
    </Card>
    <Card title="数据来源" muted="来源状态必须可追溯">
      <div class="table-wrap">
        <table>
          <thead><tr><th>来源代码</th><th>来源名称</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="row in dataSources" :key="row.code">
              <td>{{ row.code }}</td><td>{{ row.name }}</td><td>{{ row.status }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Card>
  </div>
</template>
<script setup lang="ts">
import Card from '../../components/Card.vue'
import { demoProject, dataSources } from '../../data/demoProject'
</script>