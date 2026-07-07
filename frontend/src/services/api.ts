import type { AuthResponse, CreateJobRequest, JobDetail, JobListResponse } from '../types'

const API_BASE = '/api/v1'

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

function token() {
  return localStorage.getItem('auth_token')
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  if (!headers.has('Content-Type') && options.body) headers.set('Content-Type', 'application/json')
  const authToken = token()
  if (authToken) headers.set('Authorization', `Bearer ${authToken}`)

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  if (response.status === 204) return undefined as T

  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = payload?.detail
    const message = detail?.message || detail || payload?.message || '请求失败'
    throw new ApiError(message, response.status)
  }
  return payload as T
}

export const api = {
  login(username: string, password: string) {
    return request<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    })
  },
  register(username: string, password: string, signup_code: string) {
    return request<AuthResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, password, signup_code })
    })
  },
  me() {
    return request<{ id: string; username: string; is_active: boolean }>('/auth/me')
  },
  listJobs() {
    return request<JobListResponse>('/jobs?page=1&page_size=50')
  },
  createJob(payload: CreateJobRequest) {
    return request<{ job_id: string; status: string }>('/jobs', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  getJob(jobId: string) {
    return request<JobDetail>(`/jobs/${jobId}`)
  },
  inferJob(jobId: string) {
    return request<JobDetail>(`/jobs/${jobId}/infer`, { method: 'POST' })
  },
  deleteJob(jobId: string) {
    return request<void>(`/jobs/${jobId}`, { method: 'DELETE' })
  },
  listProjects() {
    return request<any>('/projects?page=1&page_size=50')
  },
  createProject(payload: any) {
    return request<any>('/projects', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  getProject(projectId: string) {
    return request<any>(`/projects/${projectId}`)
  },
  async getBrief(projectId: string) {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return {
        goal: demo.demoProject.goal,
        target_kpi: demo.demoProject.kpi,
        current_decision_process: demo.demoProject.process,
        decision_frequency: demo.demoProject.decisionFrequency,
        cost_of_error: demo.demoProject.costOfError,
        review_status: 'confirmed'
      }
    }
    return request<any>(`/projects/${projectId}/brief`)
  },
  async updateBrief(projectId: string, payload: any) {
    if (projectId === 'demo-project') {
      return payload
    }
    return request<any>(`/projects/${projectId}/brief`, {
      method: 'PUT',
      body: JSON.stringify(payload)
    })
  },
  createReview(payload: Record<string, unknown>) {
    return request<{ status: string; knowledge_updated: boolean }>('/reviews', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  
  // Phase 2 mock methods for demo project & real project routing
  async getProjectContext(projectId: string): Promise<any> {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoProject
    }
    const res = await this.getProject(projectId)
    return {
      id: res.id,
      name: res.name,
      client: res.client_name,
      industry: res.industry,
      deliveryMode: res.delivery_mode,
      stage: res.stage,
      owner: res.owner || 'system',
      role: localStorage.getItem('workbench_role') || '产品/知识工程师'
    }
  },
  async getFields(job: any, projectId?: string): Promise<any[]> {
    const id = projectId || job?.id
    if (id === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoFields
    }
    if (!id) return []
    return request<any[]>(`/projects/${id}/fields`)
  },
  async batchReviewFields(projectId: string, payload: any) {
    if (projectId === 'demo-project') {
      return { status: 'success', reviewed_count: payload.field_names?.length || 0 }
    }
    return request<any>(`/projects/${projectId}/fields/batch-review`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  async getOpportunities(job: any, projectId?: string): Promise<any[]> {
    const id = projectId || job?.id
    if (id === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoOpportunities
    }
    if (!id) return []
    return request<any[]>(`/projects/${id}/opportunities`)
  },
  async generateOpportunities(projectId: string) {
    if (projectId === 'demo-project') {
      return { status: 'success' }
    }
    return request<any>(`/projects/${projectId}/opportunities/generate`, { method: 'POST' })
  },
  async getOpportunity(projectId: string, opportunityId: string) {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoOpportunities[0]
    }
    return request<any>(`/projects/${projectId}/opportunities/${opportunityId}`)
  },
  async batchReviewOpportunities(projectId: string, payload: any) {
    if (projectId === 'demo-project') {
      return { status: 'success' }
    }
    return request<any>(`/projects/${projectId}/opportunities/batch-review`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  async getDataGaps(projectId: string): Promise<any[]> {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.dataGaps
    }
    return request<any[]>(`/projects/${projectId}/data-gaps`)
  },
  async getValuationVariables(projectId: string): Promise<any[]> {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.valueVariables
    }
    return request<any[]>(`/projects/${projectId}/valuation-variables`)
  },
  async getReports(projectId: string): Promise<any[]> {
    if (projectId === 'demo-project') {
      return [{
        id: 'demo-report',
        project_id: 'demo-project',
        title: '国网输电通道误报治理 诊断报告',
        content: '报告已生成，包含 3 张已确认的机会卡片，预计节省人工核查工时费用 40万+/年。',
        status: 'ready'
      }]
    }
    return request<any[]>(`/projects/${projectId}/reports`)
  },
  async generateReport(projectId: string): Promise<any> {
    if (projectId === 'demo-project') {
      return { status: 'success' }
    }
    return request<any>(`/projects/${projectId}/reports/generate`, { method: 'POST' })
  }
}
