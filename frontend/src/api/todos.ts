import client from './client'
import type { Todo, TodoCreate, TodoUpdate, FilterBy, SortBy, Subtask } from '@/types/todo'
import { getUserTimezone } from '@/utils/datetime'

function normalizeRepeatForApi(repeat: TodoCreate['repeat'] | TodoUpdate['repeat']) {
  if (repeat === undefined) return undefined
  if (!repeat || repeat.type === 'none') return null
  return repeat
}

function normalizeDateTimeForApi(value: string | null | undefined): string | null | undefined {
  if (value === undefined) return undefined
  if (value === null || !value) return null
  const normalized = value.trim()
  if (!normalized) return null
  return normalized
}

function normalizeCategoryForApi(value: string | null | undefined): string | undefined {
  if (value === undefined) return undefined
  if (value === null || !value) return undefined
  const normalized = value.trim()
  return normalized || undefined
}

export async function getTodos(
  filter: FilterBy = 'all',
  sort: SortBy = 'createdAt',
  keyword: string = ''
): Promise<Todo[]> {
  const timezone = getUserTimezone()
  const response = await client.get('/api/v1/todos', {
    params: { filter, sort, keyword, timezone }
  })
  return response.data
}

export async function createTodo(payload: TodoCreate): Promise<Todo> {
  const normalizedDueDate = normalizeDateTimeForApi(payload.dueDate)
  const normalizedEndTime = normalizeDateTimeForApi(payload.endTime)
  const normalizedCategory = normalizeCategoryForApi(payload.category)

  // Convert camelCase to snake_case for backend
  const data = {
    title: payload.title.trim(),
    notes: payload.notes,
    due_date: normalizedDueDate,
    end_time: normalizedEndTime,
    priority: payload.priority,
    category: normalizedCategory ?? 'life',
    repeat: normalizeRepeatForApi(payload.repeat)
  }
  const response = await client.post('/api/v1/todos', data)
  return response.data
}

export async function getTodo(id: string): Promise<Todo> {
  const timezone = getUserTimezone()
  const response = await client.get(`/api/v1/todos/${id}`, {
    params: { timezone }
  })
  return response.data
}

export async function updateTodo(id: string, payload: TodoUpdate): Promise<Todo> {
  // Convert camelCase to snake_case for backend
  const data: any = {}
  if (payload.title !== undefined) data.title = payload.title.trim()
  if (payload.notes !== undefined) data.notes = payload.notes
  if (payload.dueDate !== undefined) data.due_date = normalizeDateTimeForApi(payload.dueDate)
  if (payload.endTime !== undefined) data.end_time = normalizeDateTimeForApi(payload.endTime)
  if (payload.priority !== undefined) data.priority = payload.priority
  if (payload.category !== undefined) {
    const normalizedCategory = normalizeCategoryForApi(payload.category)
    if (normalizedCategory !== undefined) {
      data.category = normalizedCategory
    }
  }
  if (payload.repeat !== undefined) data.repeat = normalizeRepeatForApi(payload.repeat)
  if (payload.completed !== undefined) data.completed = payload.completed

  const timezone = getUserTimezone()
  const response = await client.put(`/api/v1/todos/${id}`, data, {
    params: { timezone }
  })
  return response.data
}

export async function deleteTodo(id: string): Promise<void> {
  await client.delete(`/api/v1/todos/${id}`)
}

export async function toggleComplete(id: string): Promise<Todo> {
  const timezone = getUserTimezone()
  const response = await client.post(`/api/v1/todos/${id}/toggle`, null, {
    params: { timezone }
  })
  return response.data
}

export async function createSubtask(
  todoId: string,
  payload: { title: string; dueDate?: string; endTime?: string }
): Promise<Subtask> {
  const response = await client.post(`/api/v1/todos/${todoId}/subtasks`, {
    title: payload.title.trim(),
    due_date: normalizeDateTimeForApi(payload.dueDate),
    end_time: normalizeDateTimeForApi(payload.endTime)
  })
  return response.data
}

export async function toggleSubtask(todoId: string, subtaskId: string): Promise<Subtask> {
  const response = await client.post(`/api/v1/todos/${todoId}/subtasks/${subtaskId}/toggle`)
  return response.data
}

export async function deleteSubtask(todoId: string, subtaskId: string): Promise<void> {
  await client.delete(`/api/v1/todos/${todoId}/subtasks/${subtaskId}`)
}
