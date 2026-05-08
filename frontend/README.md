# 前端占位说明

本目录预留给 Vue 3 + TypeScript + Vite 实现的数据工作台前端。

在 MVP 阶段，建议先使用 Postman / curl 直接调用后端接口：

- `POST /api/v1/jobs` 创建任务
- `POST /api/v1/jobs/{job_id}/infer` 运行推理
- `GET  /api/v1/jobs/{job_id}` 查看任务详情

后续接入前端时，可按技术实现方案文档中的结构创建：

- `src/api/jobs.ts` 封装上述接口
- `EmergenceWorkbench.vue` 页面中提供字段输入与结果展示。
