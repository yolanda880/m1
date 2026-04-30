export interface AiPlanningRequest {
  message: string
  timezone: string
  planning_days: number
  daily_focus_hours: number
  availability_notes?: string
}

export interface AiPlannedSession {
  todo_id?: string
  title: string
  date: string
  start_time: string
  end_time: string
  minutes: number
  rationale: string
}

export interface AiTaskBreakdown {
  todo_id?: string
  title: string
  due_date?: string
  estimated_total_minutes: number
  suggested_session_count: number
  priority_reason: string
}

export interface AiPlanningResponse {
  summary: string
  scheduling_strategy: string
  daily_plan: AiPlannedSession[]
  task_breakdown: AiTaskBreakdown[]
  risks: string[]
  follow_up_questions: string[]
}
