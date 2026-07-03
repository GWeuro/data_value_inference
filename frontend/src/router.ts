import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from './pages/LoginPage.vue'
import ProjectCreatePage from './pages/ProjectCreatePage.vue'
import ProjectListPage from './pages/ProjectListPage.vue'
import WorkbenchPage from './pages/WorkbenchPage.vue'

const pageRoutes = [
  ['overview', 'P03 项目详情首页'],
  ['brief', 'P04 业务简报页'],
  ['import', 'P05 字段导入页'],
  ['field-review', 'P06 字段审核页'],
  ['objects', 'P07 业务对象映射页'],
  ['opportunities', 'P08 机会卡片列表页'],
  ['opportunity-detail', 'P09 机会卡片详情页'],
  ['data-gaps', 'P10 数据缺口页'],
  ['valuation', 'P11 价值估算页'],
  ['simulation', 'P12 情景模拟页'],
  ['report', 'P13 报告生成页'],
  ['assets', 'P14 资产回写页'],
  ['settings', 'P15 系统设置页']
] as const

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/projects' },
    { path: '/login', component: LoginPage, meta: { public: true } },
    { path: '/projects', component: ProjectListPage },
    { path: '/projects/new', component: ProjectCreatePage },
    ...pageRoutes.map(([id, title]) => ({
      path: `/projects/:id/${id}`,
      component: WorkbenchPage,
      meta: { pageId: id, title }
    })),
    { path: '/projects/:pathMatch(.*)*', redirect: '/projects' }
  ],
  scrollBehavior() {
    return { top: 0 }
  }
})

router.beforeEach((to) => {
  if (to.meta.public) return true
  if (!localStorage.getItem('auth_token')) return { path: '/login', query: { redirect: to.fullPath } }
  return true
})

export default router
