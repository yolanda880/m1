<template>
  <el-card class="todo-item" :class="{ completed: displayCompleted, overdue: isOverdueTask }">
    <div class="todo-content">
      <div class="todo-details">
        <div class="todo-title-row">
          <div class="todo-title-main">
            <el-checkbox
              v-if="!isRecurringTask"
              class="todo-complete-checkbox"
              :model-value="todo.completed"
              @change="handleToggle"
              size="large"
            />
            <span v-else class="todo-complete-placeholder"></span>
            <div class="todo-title" :class="{ 'completed-text': displayCompleted }">
              {{ todo.title }}
            </div>
          </div>
          <div class="todo-actions">
            <el-button type="primary" :icon="Edit" circle @click="handleEdit" />
            <el-button type="danger" :icon="Delete" circle @click="handleDelete" />
          </div>
        </div>

        <div class="todo-meta">
          <el-tag :type="priorityType" size="small">
            {{ PRIORITY_LABELS[todo.priority] }}
          </el-tag>

          <el-tag type="info" size="small">
            {{ CATEGORY_LABELS[todo.category] || todo.category }}
          </el-tag>

          <span v-if="todo.due_date" class="due-date" :class="{ 'overdue-text': isOverdueTask }">
            <el-icon><Clock /></el-icon>
            {{ formatDateOnly(todo.due_date) }}
          </span>

          <span v-if="todo.due_date" class="task-time">
            <el-icon><Timer /></el-icon>
            {{ formatTime(todo.due_date) }}
          </span>

          <span v-if="repeatDisplay" class="repeat-info">
            <el-icon><Refresh /></el-icon>
            {{ repeatDisplay }}
          </span>

          <span v-if="durationDisplay" class="duration">
            <el-icon><Timer /></el-icon>
            {{ durationDisplay }}
          </span>

          <span v-if="(todo.focus_seconds || 0) > 0" class="focus-duration">
            <span class="tomato-icon">🍅</span>
            {{ formatFocusDuration(todo.focus_seconds || 0) }}
          </span>
        </div>

        <div v-if="todo.notes" class="todo-notes">
          {{ todo.notes }}
        </div>

        <div v-if="todo.subtasks?.length" class="subtask-section">
          <div class="subtask-header">
            <span>&#23376;&#20219;&#21153;</span>
            <span class="subtask-count">
              {{ completedSubtasksCount }}/{{ todo.subtasks?.length || 0 }}
            </span>
          </div>

          <div class="subtask-list">
            <div v-for="subtask in todo.subtasks" :key="subtask.id" class="subtask-item">
              <div class="subtask-main">
                <div class="subtask-line">
                  <el-checkbox
                    :model-value="subtask.completed"
                    @change="() => handleToggleSubtask(subtask.id)"
                  />
                  <span :class="{ 'completed-text': subtask.completed }">{{ subtask.title }}</span>
                </div>
                <div v-if="subtask.due_date || subtask.end_time" class="subtask-time-meta">
                  <span v-if="subtask.due_date" class="subtask-time">
                    <el-icon><Clock /></el-icon>
                    {{ formatDateOnly(subtask.due_date) }} {{ formatTime(subtask.due_date) }}
                  </span>
                  <span v-if="subtask.end_time" class="subtask-time">
                    <el-icon><Timer /></el-icon>
                    {{ formatDateOnly(subtask.end_time) }} {{ formatTime(subtask.end_time) }}
                  </span>
                  <span v-if="(subtask.focus_seconds || 0) > 0" class="subtask-time">
                    <span class="tomato-icon">🍅</span>
                    {{ formatFocusDuration(subtask.focus_seconds || 0) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { Edit, Delete, Clock, Refresh, Timer } from '@element-plus/icons-vue'
import type { Todo } from '@/types/todo'
import { PRIORITY_LABELS, CATEGORY_LABELS } from '@/types/todo'
import { formatDateOnly, formatTime, formatDuration, isOverdue, getRepeatDisplay } from '@/utils/datetime'
import { useTodoStore } from '@/stores/todos'

const props = defineProps<{
  todo: Todo
}>()

const router = useRouter()
const todoStore = useTodoStore()

const priorityType = computed(() => {
  const map = { high: 'danger', medium: 'warning', low: 'success' }
  return map[props.todo.priority] as 'danger' | 'warning' | 'success'
})

const isRecurringTask = computed(() => {
  const repeatType = props.todo.repeat?.type
  return repeatType === 'daily' || repeatType === 'weekly'
})

const displayCompleted = computed(() => {
  return !isRecurringTask.value && props.todo.completed
})

const isOverdueTask = computed(() => {
  const hasActiveRepeat = !!props.todo.repeat && props.todo.repeat.type !== 'none'
  return isOverdue(props.todo.due_date, props.todo.completed, hasActiveRepeat)
})

const repeatDisplay = computed(() => {
  return getRepeatDisplay(props.todo.repeat)
})

const durationDisplay = computed(() => {
  if (props.todo.due_date && props.todo.end_time) {
    return formatDuration(props.todo.due_date, props.todo.end_time)
  }
  return ''
})

const completedSubtasksCount = computed(() => {
  return (props.todo.subtasks || []).filter((subtask) => subtask.completed).length
})

function formatFocusDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  const leftMins = mins % 60
  if (leftMins === 0) return `${hours}h`
  return `${hours}h ${leftMins}m`
}

async function handleToggle() {
  await todoStore.toggleComplete(props.todo.id)
}

async function handleToggleSubtask(subtaskId: string) {
  await todoStore.toggleSubtask(props.todo.id, subtaskId)
}

function handleEdit() {
  router.push(`/todo/${props.todo.id}/edit`)
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm('\u786e\u5b9a\u8981\u5220\u9664\u8fd9\u4e2a\u4efb\u52a1\u5417\uff1f', '\u786e\u8ba4\u5220\u9664', {
      confirmButtonText: '\u5220\u9664',
      cancelButtonText: '\u53d6\u6d88',
      type: 'warning'
    })
    await todoStore.deleteTodo(props.todo.id)
  } catch {
    // User cancelled
  }
}
</script>

<style scoped>
.todo-item {
  margin-bottom: 12px;
  transition: all 0.3s;
}

.todo-item:hover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.todo-item.overdue {
  border-left: 4px solid var(--el-color-danger);
}

.todo-content {
  display: flex;
  align-items: flex-start;
  gap: 16px;
}

.todo-details {
  flex: 1;
  min-width: 0;
}

.todo-title {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 0;
  word-break: break-word;
}

.todo-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.todo-title-main {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.todo-complete-checkbox {
  flex-shrink: 0;
}

.todo-complete-placeholder {
  display: inline-block;
  width: 22px;
  height: 22px;
  flex-shrink: 0;
}

.todo-title.completed-text {
  text-decoration: line-through;
  color: var(--el-text-color-secondary);
}

.todo-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.due-date,
.task-time,
.repeat-info,
.duration,
.focus-duration {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tomato-icon {
  line-height: 1;
}

.overdue-text {
  color: var(--el-color-danger);
  font-weight: 500;
}

.todo-notes {
  margin-top: 8px;
  font-size: 14px;
  color: var(--el-text-color-secondary);
  line-height: 1.5;
}

.subtask-section {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed var(--el-border-color-light);
}

.subtask-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
}

.subtask-count {
  font-variant-numeric: tabular-nums;
}

.subtask-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.subtask-item {
  display: flex;
  align-items: flex-start;
  padding: 4px 0;
}

.subtask-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.subtask-line {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.subtask-time-meta {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  color: var(--el-text-color-secondary);
  font-size: 12px;
  margin-left: 24px;
}

.subtask-time {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.todo-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  justify-content: flex-end;
  margin-left: auto;
  min-width: 84px;
}

.todo-actions :deep(.el-button.is-circle) {
  width: 38px;
  height: 38px;
}

@media (max-width: 768px) {
  .todo-content {
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }

  .todo-title-row {
    align-items: center;
    gap: 10px;
  }

  .todo-details {
    width: 100%;
  }

  .subtask-time-meta {
    margin-left: 0;
  }
}
</style>
