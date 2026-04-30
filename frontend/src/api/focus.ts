import client from './client'

export interface FocusSession {
  id: string
  duration_seconds: number
  todo_id?: string
  subtask_id?: string
  completed_at: string
  created_at: string
}

export async function getFocusSessions(days: number = 30): Promise<FocusSession[]> {
  const response = await client.get('/api/v1/focus/sessions', {
    params: { days }
  })
  return response.data
}

export async function createFocusSession(payload: {
  durationSeconds: number
  completedAt?: string
  todoId?: string
  subtaskId?: string
}): Promise<FocusSession> {
  const response = await client.post('/api/v1/focus/sessions', {
    duration_seconds: payload.durationSeconds,
    completed_at: payload.completedAt,
    todo_id: payload.todoId,
    subtask_id: payload.subtaskId
  })
  return response.data
}
