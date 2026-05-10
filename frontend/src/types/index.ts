export interface DashboardStats {
  status_distribution: Record<string, number>
  type_distribution: Record<string, number>
  today: {
    total: number
    success: number
    failed: number
  }
  daily_trend: { date: string; count: number }[]
  recent_events: RecentEvent[]
  avg_duration_ms: number
  total_events: number
  total_logs: number
}

export interface RecentEvent {
  event_id: string
  workflow_type: string
  status: string
  triggered_by: string | null
  created_at: string
  log_count: number
}

export interface WorkflowEvent {
  event_id: string
  workflow_type: string
  status: string
  triggered_by: number | null
  target_user: number | null
  transaction_id: string
  payload: Record<string, unknown>
  result: Record<string, unknown>
  error_message: string
  started_at: string | null
  completed_at: string | null
  created_at: string
  updated_at: string
  log_count: number
  triggered_by_name?: string
  target_user_name?: string
}

export interface AutomationLog {
  log_id: string
  workflow_event: string | null
  action: string
  log_level: string
  message: string
  details: Record<string, unknown>
  performed_by: number | null
  performed_by_name: string | null
  success: boolean
  duration_ms: number | null
  created_at: string
}

export interface TimelineResponse {
  timeline: TimelineEntry[]
}

export interface TimelineEntry {
  hour: string
  total: number
  completed: number
  failed: number
}

export interface AIInsights {
  period: string
  total_workflows: number
  success_rate: number
  failed_count: number
  top_error_actions: { action: string; count: number }[]
  most_failed_types: { workflow_type: string; count: number }[]
  recommendations: string[]
}

export interface AnalysisResult {
  sentiment: string
  urgency: string
  suggested_response: string
  category: string
  confidence: number
}

export interface EmailSummary {
  subject: string
  summary: string
  extracted_tasks: string[]
  key_points: string[]
  priority: string
  suggested_labels: string[]
}
