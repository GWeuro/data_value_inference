import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from './pages/LoginPage.vue'
import ProjectCreatePage from './pages/ProjectCreatePage.vue'
import ProjectListPage from './pages/ProjectListPage.vue'
import WorkbenchLayout from './layouts/WorkbenchLayout.vue'

// Import all workbench pages
import OverviewPage from './pages/workbench/OverviewPage.vue'
import BriefPage from './pages/workbench/BriefPage.vue'
import ImportPage from './pages/workbench/ImportPage.vue'
import FieldReviewPage from './pages/workbench/FieldReviewPage.vue'
import ObjectsPage from './pages/workbench/ObjectsPage.vue'
import OpportunitiesPage from './pages/workbench/OpportunitiesPage.vue'
import OpportunityDetailPage from './pages/workbench/OpportunityDetailPage.vue'
import DataGapsPage from './pages/workbench/DataGapsPage.vue'
import ValuationPage from './pages/workbench/ValuationPage.vue'
import SimulationPage from './pages/workbench/SimulationPage.vue'
import ReportPage from './pages/workbench/ReportPage.vue'
import AssetsPage from './pages/workbench/AssetsPage.vue'
import SettingsPage from './pages/workbench/SettingsPage.vue'
import { api } from './services/api'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/projects' },
    { path: '/login', component: LoginPage, meta: { public: true } },
    { path: '/projects', component: ProjectListPage },
    { path: '/projects/new', component: ProjectCreatePage },
    {
      path: '/projects/:id',
      component: WorkbenchLayout,
      redirect: '/projects/:id/overview',
      children: [
        { path: 'overview', name: 'overview', component: OverviewPage, meta: { title: '项目详情首页' } },
        { path: 'brief', name: 'brief', component: BriefPage, meta: { title: '业务简报' } },
        { path: 'import', name: 'import', component: ImportPage, meta: { title: '字段导入' } },
        { path: 'field-review', name: 'field-review', component: FieldReviewPage, meta: { title: '字段审核' } },
        { path: 'objects', name: 'objects', component: ObjectsPage, meta: { title: '业务对象映射' } },
        { path: 'opportunities', name: 'opportunities', component: OpportunitiesPage, meta: { title: '机会卡片列表' } },
        { path: 'opportunity-detail/:opportunityId?', name: 'opportunity-detail', component: OpportunityDetailPage, meta: { title: '机会卡片详情' } },
        { path: 'data-gaps', name: 'data-gaps', component: DataGapsPage, meta: { title: '数据缺口' } },
        { path: 'valuation', name: 'valuation', component: ValuationPage, meta: { title: '价值估算' } },
        { path: 'simulation', name: 'simulation', component: SimulationPage, meta: { title: '情景模拟' } },
        { path: 'report', name: 'report', component: ReportPage, meta: { title: '报告生成' } },
        { path: 'assets', name: 'assets', component: AssetsPage, meta: { title: '资产回写' } },
        { path: 'settings', name: 'settings', component: SettingsPage, meta: { title: '系统设置' } }
      ]
    },
    { path: '/projects/:pathMatch(.*)*', redirect: '/projects' }
  ],
  scrollBehavior() {
    return { top: 0 }
  }
})

router.beforeEach(async (to) => {
  if (to.meta.public) return true
  if (!localStorage.getItem('auth_token')) {
    const restored = await api.restoreSession()
    if (!restored) return { path: '/login', query: { redirect: to.fullPath } }
  }
  return true
})

export default router
