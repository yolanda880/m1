<template>
  <el-card class="todo-item" :class="{ completed: displayCompleted, overdue: isOverdueTask }">
    <div class="todo-content">
      <el-checkbox
        v-if="!isRecurringTask"
        :model-value="todo.completed"
        @change="handleToggle"
        size="large"
      />

      <div class="todo-details">
        <div class="todo-title" :class="{ 'completed-text': displayCompleted }">
          {{ todo.title }}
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
        </div>

        <div v-if="todo.notes" class="todo-notes">
          {{ todo.notes }}
        </div>

        <div class="subtask-section">
          <div class="subtask-header">
            <span>&#23376;&#20219;&#21153;</span>
            <span class="subtask-count">
              {{ completedSubtasksCount }}/{{ todo.subtasks?.length || 0 }}
            </span>
          </div>

          <div class="subtask-create">
            <el-input
              v-model="subtaskInput"
              placeholder="&#28155;&#21152;&#23376;&#20219;&#21153;"
              @keyup.enter="handleCreateSubtask"
              clearable
            />
            <el-date-picker
              v-model="subtaskDueDate"
              type="datetime"
              placeholder="&#21040;&#26399;&#26102;&#38388;"
              format="YYYY-MM-DD HH:mm"
              value-format="YYYY-MM-DDTHH:mm:ss"
            />
            <el-date-picker
              v-model="subtaskEndTime"
              type="datetime"
              placeholder="&#32467;&#26463;&#26102;&#38388;"
              format="YYYY-MM-DD HH:mm"
              value-format="YYYY-MM-DDTHH:mm:ss"
            />
            <el-button type="primary" plain @click="handleCreateSubtask">
              &#28155;&#21152;
            </el-button>
          </div>

          <div v-if="todo.subtasks?.length" class="subtask-list">
            <div v-for="subtask in todo.subtasks" :key="subtask.id" class="subtask-item">
              <div class="subtask-main">
                <el-checkbox
                  :model-value="subtask.completed"
                  @change="() => handleToggleSubtask(subtask.id)"
                >
                  <span :class="{ 'completed-text': subtask.completed }">{{ subtask.title }}</span>
                </el-checkbox>
                <div v-if="subtask.due_date || subtask.end_time" class="subtask-time-meta">
                  <span v-if="subtask.due_date" class="subtask-time">
                    <el-icon><Clock /></el-icon>
                    {{ formatDateOnly(subtask.due_date) }} {{ formatTime(subtask.due_date) }}
                  </span>
                  <span v-if="subtask.end_time" class="subtask-time">
                    <el-icon><Timer /></el-icon>
                    {{ formatDateOnly(subtask.end_time) }} {{ formatTime(subtask.end_time) }}
                  </span>
                </div>
              </div>
              <el-button
                type="danger"
                link
                :icon="Delete"
                @click="() => handleDeleteSubtask(subtask.id)"
              />
            </div>
          </div>
        </div>
      </div>

      <div class="todo-actions">
        <el-button type="primary" :icon="Edit" circle @click="handleEdit" />
        <el-button type="danger" :icon="Delete" circle @click="handleDelete" />
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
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

const subtaskInput = ref('')
const subtaskDueDate = ref<string | undefined>(undefined)
const subtaskEndTime = ref<string | undefined>(undefined)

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

async function handleToggle() {
  await todoStore.toggleComplete(props.todo.id)
}

async function handleCreateSubtask() {
  const title = subtaskInput.value.trim()
  if (!title) return

  if (subtaskDueDate.value && subtaskEndTime.value) {
    if (new Date(subtaskEndTime.value) <= new Date(subtaskDueDate.value)) {
      ElMessage.error('\u5b50\u4efb\u52a1\u7ed3\u675f\u65f6\u95f4\u5fc5\u987b\u665a\u4e8e\u5230\u671f\u65f6\u95f4')
      return
    }
  }

  await todoStore.createSubtask(props.todo.id, {
    title,
    dueDate: subtaskDueDate.value,
    endTime: subtaskEndTime.value
  })
  subtaskInput.value = ''
  subtaskDueDate.value = undefined
  subtaskEndTime.value = undefined
}

async function handleToggleSubtask(subtaskId: string) {
  await todoStore.toggleSubtask(props.todo.id, subtaskId)
}

async function handleDeleteSubtask(subtaskId: string) {
  await todoStore.deleteSubtask(props.todo.id, subtaskId)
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
  margin-bottom: 8px;
  word-break: break-word;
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
.duration {
  display: flex;
  align-items: center;
  gap: 4px;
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

.subtask-create {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
}

.subtask-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.subtask-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 4px 0;
}

.subtask-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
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
}

@media (max-width: 768px) {
  .todo-content {
    flex-direction: column;
  }

  .todo-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .subtask-create {
    flex-direction: column;
  }
}
</style>
