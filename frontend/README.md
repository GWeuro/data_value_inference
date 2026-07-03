# 数据价值诊断工作台前端

Vue 3 + TypeScript + Vite implementation for the 15-page prototype workbench.

## Development

```bash
npm install
npm run dev
```

Vite proxies `/api/v1` to `http://localhost:8080`.

## Build

```bash
npm run typecheck
npm run build
```

The FastAPI app serves `frontend/dist` when it exists and falls back to the source `frontend/index.html` during local development.
