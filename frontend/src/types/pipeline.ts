
export interface PipelineRecord {
  id: number
  pipeline_id: string
  workspace_id: string
  pipeline_name: string
  description: string | null
  status: string
  configuration: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface PipelineRegistrationPayload {
  pipeline_name: string
  description?: string
  script: File
  requirements?: File
  configuration: Record<string, unknown>
}
