export type Priority = 'high' | 'medium' | 'low'
export type Category = string
export type RepeatType = 'none' | 'daily' | 'weekly'
export type FilterBy = 'all' | 'today' | 'week' | 'overdue' | 'completed'
export type SortBy = 'dueDate' | 'priority' | 'createdAt'

export interface RepeatConfig {
  type: RepeatType
  weekdays?: number[] // 0=Monday, 6=Sunday
}

export interface Subtask {
  id: string
  todo_id: string
  title: string
  due_date?: string
  end_time?: string
  completed: boolean
  focus_seconds?: number
  created_at: string
  completed_at?: string
}

export interface Todo {
  id: string
  title: string
  notes?: string
  due_date?: string
  end_time?: string
  completed: boolean
  priority: Priority
  category: Category
  created_at: string
  completed_at?: string
  focus_seconds?: number
  repeat?: RepeatConfig
  subtasks: Subtask[]
}

export interface TodoCreate {
  title: string
  notes?: string
  dueDate?: string
  endTime?: string
  priority: Priority
  category: Category
  repeat?: RepeatConfig
}

export interface TodoUpdate {
  title?: string
  notes?: string
  dueDate?: string
  endTime?: string
  priority?: Priority
  category?: Category
  repeat?: RepeatConfig
  completed?: boolean
}

export const PRIORITY_LABELS: Record<Priority, string> = {
  high: '高',
  medium: '中',
  low: '低'
}

export const CATEGORY_LABELS: Record<string, string> = {
  study: '学习',
  work: '工作',
  life: '生活',
  other: '其他'
}

export const DEFAULT_CATEGORIES = ['study', 'work', 'life', 'other']

export const REPEAT_TYPE_LABELS: Record<RepeatType, string> = {
  none: '不重复',
  daily: '每天',
  weekly: '每周'
}

export const WEEKDAY_LABELS = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

export const FILTER_LABELS: Record<FilterBy, string> = {
  all: '全部',
  today: '今天',
  week: '本周',
  overdue: '已逾期',
  completed: '已完成'
}

export const SORT_LABELS: Record<SortBy, string> = {
  dueDate: '按到期日期',
  priority: '按优先级',
  createdAt: '按创建时间'
}
