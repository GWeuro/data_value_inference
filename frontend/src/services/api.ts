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
  getBrief(projectId: string) {
    return request<any>(`/projects/${projectId}/brief`)
  },
  updateBrief(projectId: string, payload: any) {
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
  
  // Phase 2 mock methods for demo project
  async getProjectContext(projectId: string): Promise<any> {
    if (projectId === 'demo-project') {
      const demo = await import('../data/demoProject')
      return demo.demoProject
    }
    throw new Error('Not implemented for real projects yet')
  },
  async getFields(job: any): Promise<any[]> {
    if (!job) return []
    return request<any[]>(`/projects/${job.id}/fields`)
  },
  async batchReviewFields(projectId: string, payload: any) {
    return request<any>(`/projects/${projectId}/fields/batch-review`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  async getOpportunities(job: any): Promise<any[]> {
    if (!job) return []
    return request<any[]>(`/projects/${job.id}/opportunities`)
  },
  async generateOpportunities(projectId: string) {
    return request<any>(`/projects/${projectId}/opportunities/generate`, { method: 'POST' })
  },
  async getOpportunity(projectId: string, opportunityId: string) {
    return request<any>(`/projects/${projectId}/opportunities/${opportunityId}`)
  },
  async batchReviewOpportunities(projectId: string, payload: any) {
    return request<any>(`/projects/${projectId}/opportunities/batch-review`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },
  async getDataGaps(projectId: string): Promise<any[]> {
    return request<any[]>(`/projects/${projectId}/data-gaps`)
  },
  async getValuationVariables(projectId: string): Promise<any[]> {
    return request<any[]>(`/projects/${projectId}/valuation-variables`)
  },
  async getReports(projectId: string): Promise<any[]> {
    return request<any[]>(`/projects/${projectId}/reports`)
  },
  async generateReport(projectId: string): Promise<any> {
    return request<any>(`/projects/${projectId}/reports/generate`, { method: 'POST' })
  }
}
