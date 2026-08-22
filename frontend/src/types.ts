export type JobStatus = 'pending' | 'running' | 'succeeded' | 'failed'

export interface AuthResponse {
  access_token: string
  token_type: string
  username: string
}

export interface JobSummary {
  id: string
  name: string
  status: JobStatus
  field_count: number
  created_at: string
}

export interface JobListResponse {
  items: JobSummary[]
  total: number
  page: number
  page_size: number
}

export interface SingleFieldValue {
  raw_field: string
  normalized_meaning: string
  value_tags: string[]
  potential_use: string
  confidence: number
  reasoning: string
}

export interface EmergentScenario {
  fields: string[]
  scenario_name: string
  business_goals: string[]
  logic: string
  outputs: string[]
  confidence: number
  why_combination_matters: string
  data_gaps: string[]
}

export interface JobDetail extends JobSummary {
  raw_input: string
  goals: string[]
  scenario_ids: string[]
  error_code?: string | null
  error_message?: string | null
  single_field_values?: SingleFieldValue[] | null
  emergent_scenarios?: EmergentScenario[] | null
  value_summary?: string | null
  project_entry_points?: string[] | null
}

export interface CreateJobRequest {
  name: string
  input_type?: string
  raw_input: string
  goals: string[]
  scenario_ids?: string[]
}

export interface Field {
  id?: string
  name: string
  source: string
  tag: string
  use: string
  status: string
}

export interface Opportunity {
  id?: string
  title: string
  issue: string
  action: string
  kpi: string
  valueType: string
  status: string
  fields: string[]
  dataGaps: string[]
  responsibleRole?: string
  score?: number
  confidence?: number
}

export interface GateBlocker {
  code: string
  message: string
  recovery: string
}

export interface GateStatus {
  code: string
  name: string
  passed: boolean
  blockers: GateBlocker[]
}

export interface GateStatusResponse {
  project_id: string
  delivery_mode: string
  gates: GateStatus[]
}

export interface FlowStep {
  id: string
  title: string
  path: string
  status: 'current' | 'completed' | 'available' | 'locked' | 'needs_revalidation' | 'blocked'
}

export interface Project {
  id: string
  name: string
  client: string
  industry: string
  deliveryMode: string
  stage: string
  owner: string
  role: string
}

export interface BusinessBrief {
  goal: string
  kpi: string
  process: string
  decisionFrequency: string
  costOfError: string
}
