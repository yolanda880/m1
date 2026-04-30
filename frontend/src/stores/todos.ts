import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Todo, FilterBy, SortBy, TodoCreate, TodoUpdate } from '@/types/todo'
import * as todoApi from '@/api/todos'
import { ElMessage } from 'element-plus'

function getErrorMessage(error: unknown, fallback: string): string {
  const detail = (error as any)?.response?.data?.detail
  if (Array.isArray(detail) && detail.length > 0) {
    const first = detail[0]
    if (first?.msg) return first.msg
  }
  if (typeof detail === 'string' && detail.trim()) return detail
  return fallback
}

export const useTodoStore = defineStore('todos', () => {
  // State
  const todos = ref<Todo[]>([])
  const loading = ref(false)
  const currentFilter = ref<FilterBy>('all')
  const currentSort = ref<SortBy>('createdAt')
  const currentKeyword = ref('')

  // Actions
  async function fetchTodos() {
    loading.value = true
    try {
      todos.value = await todoApi.getTodos(
        currentFilter.value,
        currentSort.value,
        currentKeyword.value
      )
    } catch (error) {
      console.error('Failed to fetch todos:', error)
    } finally {
      loading.value = false
    }
  }

  async function createTodo(payload: TodoCreate) {
    loading.value = true
    try {
      const newTodo = await todoApi.createTodo(payload)
      await fetchTodos() // Refresh list
      ElMessage.success('任务创建成功')
      return newTodo
    } catch (error) {
      console.error('Failed to create todo:', error)
      ElMessage.error(getErrorMessage(error, '创建任务失败'))
      throw error
    } finally {
      loading.value = false
    }
  }

  async function updateTodo(id: string, payload: TodoUpdate) {
    loading.value = true
    try {
      const updatedTodo = await todoApi.updateTodo(id, payload)
      await fetchTodos() // Refresh list
      ElMessage.success('任务更新成功')
      return updatedTodo
    } catch (error) {
      console.error('Failed to update todo:', error)
      ElMessage.error(getErrorMessage(error, '更新任务失败'))
      throw error
    } finally {
      loading.value = false
    }
  }

  async function deleteTodo(id: string) {
    loading.value = true
    try {
      await todoApi.deleteTodo(id)
      await fetchTodos() // Refresh list
      ElMessage.success('任务删除成功')
    } catch (error) {
      console.error('Failed to delete todo:', error)
      ElMessage.error(getErrorMessage(error, '删除任务失败'))
      throw error
    } finally {
      loading.value = false
    }
  }

  async function toggleComplete(id: string) {
    try {
      await todoApi.toggleComplete(id)
      await fetchTodos() // Refresh list
    } catch (error) {
      console.error('Failed to toggle complete:', error)
      throw error
    }
  }

  async function createSubtask(
    todoId: string,
    payload: { title: string; dueDate?: string; endTime?: string }
  ) {
    try {
      await todoApi.createSubtask(todoId, payload)
      await fetchTodos()
      ElMessage.success('子任务已添加')
    } catch (error) {
      console.error('Failed to create subtask:', error)
      ElMessage.error(getErrorMessage(error, '添加子任务失败'))
      throw error
    }
  }

  async function toggleSubtask(todoId: string, subtaskId: string) {
    try {
      await todoApi.toggleSubtask(todoId, subtaskId)
      await fetchTodos()
    } catch (error) {
      console.error('Failed to toggle subtask:', error)
      ElMessage.error(getErrorMessage(error, '更新子任务状态失败'))
      throw error
    }
  }

  async function deleteSubtask(todoId: string, subtaskId: string) {
    try {
      await todoApi.deleteSubtask(todoId, subtaskId)
      await fetchTodos()
      ElMessage.success('子任务已删除')
    } catch (error) {
      console.error('Failed to delete subtask:', error)
      ElMessage.error(getErrorMessage(error, '删除子任务失败'))
      throw error
    }
  }

  async function setKeywordAndSearch(keyword: string) {
    currentKeyword.value = keyword
    await fetchTodos()
  }

  async function clearKeyword(shouldFetch: boolean = true) {
    currentKeyword.value = ''
    if (shouldFetch) {
      await fetchTodos()
    }
  }

  function clearState() {
    todos.value = []
    currentFilter.value = 'all'
    currentSort.value = 'createdAt'
    currentKeyword.value = ''
  }

  function setFilter(filter: FilterBy) {
    currentFilter.value = filter
    clearKeyword(false)
    fetchTodos()
  }

  function setSort(sort: SortBy) {
    currentSort.value = sort
    clearKeyword(false)
    fetchTodos()
  }

  return {
    // State
    todos,
    loading,
    currentFilter,
    currentSort,
    currentKeyword,
    // Actions
    fetchTodos,
    createTodo,
    updateTodo,
    deleteTodo,
    toggleComplete,
    createSubtask,
    toggleSubtask,
    deleteSubtask,
    setKeywordAndSearch,
    clearKeyword,
    clearState,
    setFilter,
    setSort
  }
})
