<template>
  <el-form
    ref="formRef"
    :model="formData"
    :rules="rules"
    label-width="100px"
    label-position="top"
  >
    <el-form-item label="标题" prop="title" required>
      <el-input
        v-model="formData.title"
        placeholder="请输入任务标题"
        maxlength="255"
        show-word-limit
      />
    </el-form-item>

    <el-form-item label="备注" prop="notes">
      <el-input
        v-model="formData.notes"
        type="textarea"
        :rows="3"
        placeholder="请输入任务备注（可选）"
        maxlength="1000"
        show-word-limit
      />
    </el-form-item>

    <el-form-item label="优先级" prop="priority">
      <el-radio-group v-model="formData.priority">
        <el-radio label="high">高</el-radio>
        <el-radio label="medium">中</el-radio>
        <el-radio label="low">低</el-radio>
      </el-radio-group>
    </el-form-item>

    <el-form-item label="分类" prop="category">
      <el-radio-group v-model="formData.category">
        <el-radio label="study">学习</el-radio>
        <el-radio label="work">工作</el-radio>
        <el-radio label="life">生活</el-radio>
        <el-radio label="other">其他</el-radio>
      </el-radio-group>
    </el-form-item>

    <RepeatConfig v-model="formData.repeat" ref="repeatConfigRef" />

    <el-form-item v-if="isRecurringMode" label="执行时间" prop="repeatTime">
      <el-time-picker
        v-model="formData.repeatTime"
        placeholder="选择每天/每周执行时间"
        format="HH:mm"
        value-format="HH:mm:ss"
        style="width: 100%"
      />
    </el-form-item>

    <el-form-item v-else label="到期时间" prop="dueDate">
      <el-date-picker
        v-model="formData.dueDate"
        type="datetime"
        placeholder="选择到期时间（可选）"
        format="YYYY-MM-DD HH:mm"
        value-format="YYYY-MM-DDTHH:mm:ss"
        style="width: 100%"
      />
    </el-form-item>

    <el-form-item v-if="!isRecurringMode" label="结束时间" prop="endTime">
      <el-date-picker
        v-model="formData.endTime"
        type="datetime"
        placeholder="选择结束时间（可选）"
        format="YYYY-MM-DD HH:mm"
        value-format="YYYY-MM-DDTHH:mm:ss"
        style="width: 100%"
      />
    </el-form-item>

    <el-form-item v-if="isEditMode" label="子任务管理">
      <div class="subtask-manager">
        <div class="subtask-create-row">
          <el-input
            v-model="subtaskTitleInput"
            placeholder="添加子任务"
            @keyup.enter="handleCreateSubtask"
            clearable
          />
          <el-date-picker
            v-model="subtaskDueDateInput"
            type="datetime"
            placeholder="到期时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
          />
          <el-date-picker
            v-model="subtaskEndTimeInput"
            type="datetime"
            placeholder="结束时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
          />
          <el-button type="primary" @click="handleCreateSubtask">添加</el-button>
        </div>

        <div v-if="subtasks.length === 0" class="subtask-empty">暂无子任务</div>

        <div v-else class="subtask-list">
          <div v-for="subtask in subtasks" :key="subtask.id" class="subtask-item">
            <div class="subtask-main">
              <span :class="{ 'subtask-title-completed': subtask.completed }">{{ subtask.title }}</span>
              <div v-if="subtask.due_date || subtask.end_time" class="subtask-time-meta">
                <span v-if="subtask.due_date">到期：{{ formatDate(subtask.due_date) }}</span>
                <span v-if="subtask.end_time">结束：{{ formatDate(subtask.end_time) }}</span>
              </div>
            </div>
            <div class="subtask-actions">
              <el-button type="danger" link @click="() => handleDeleteSubtask(subtask.id)">删除</el-button>
            </div>
          </div>
        </div>
      </div>
    </el-form-item>

    <el-form-item>
      <el-button type="primary" @click="handleSubmit" :loading="loading">
        {{ isEditMode ? '更新' : '创建' }}
      </el-button>
      <el-button @click="handleCancel">取消</el-button>
    </el-form-item>
  </el-form>
</template>

<script setup lang="ts">
import dayjs from 'dayjs'
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import type {
  TodoCreate,
  TodoUpdate,
  Priority,
  Category,
  Subtask,
  RepeatConfig as RepeatConfigType
} from '@/types/todo'
import { DEFAULT_CATEGORIES } from '@/types/todo'
import RepeatConfig from './RepeatConfig.vue'
import { useTodoStore } from '@/stores/todos'
import { createSubtask, deleteSubtask, getTodo } from '@/api/todos'
import { formatDate } from '@/utils/datetime'

const router = useRouter()
const route = useRoute()
const todoStore = useTodoStore()

const formRef = ref<FormInstance>()
const repeatConfigRef = ref<InstanceType<typeof RepeatConfig>>()
const loading = ref(false)
const subtasks = ref<Subtask[]>([])
const subtaskTitleInput = ref('')
const subtaskDueDateInput = ref<string | undefined>(undefined)
const subtaskEndTimeInput = ref<string | undefined>(undefined)

const isEditMode = computed(() => !!route.params.id)

interface FormData {
  title: string
  notes?: string
  dueDate?: string
  repeatTime?: string
  endTime?: string
  priority: Priority
  category: Category
  repeat?: RepeatConfigType
}

const formData = reactive<FormData>({
  title: '',
  notes: '',
  dueDate: undefined,
  repeatTime: undefined,
  endTime: undefined,
  priority: 'medium',
  category: 'life',
  repeat: undefined
})

const isRecurringMode = computed(() => {
  const repeatType = formData.repeat?.type
  return repeatType === 'daily' || repeatType === 'weekly'
})

const rules: FormRules = {
  title: [
    { required: true, message: '请输入任务标题', trigger: 'blur' },
    { min: 1, max: 255, message: '标题长度在 1 到 255 个字符', trigger: 'blur' }
  ],
  endTime: [
    {
      validator: (rule, value, callback) => {
        if (isRecurringMode.value) {
          callback()
          return
        }

        if (value && formData.dueDate) {
          if (new Date(value) <= new Date(formData.dueDate)) {
            callback(new Error('结束时间必须晚于到期时间'))
          } else {
            callback()
          }
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
  ],
  category: [
    {
      validator: (_, value, callback) => {
        if (!value) {
          callback(new Error('请选择分类'))
          return
        }
        callback()
      },
      trigger: ['change', 'blur']
    }
  ]
}

function normalizeCategory(category: string): Category {
  const normalized = (category || '').trim()
  return (DEFAULT_CATEGORIES.includes(normalized) ? normalized : 'other') as Category
}

onMounted(async () => {
  formData.category = normalizeCategory(formData.category)
  if (isEditMode.value) {
    await loadTodo()
  }
})

watch(
  () => formData.repeat?.type,
  (type) => {
    const recurring = type === 'daily' || type === 'weekly'
    if (recurring) {
      if (!formData.repeatTime && formData.dueDate) {
        formData.repeatTime = dayjs(formData.dueDate).format('HH:mm:ss')
      }
      formData.endTime = undefined
    } else {
      formData.repeatTime = undefined
    }
  }
)

async function loadTodo() {
  try {
    loading.value = true
    const todo = await getTodo(route.params.id as string)

    formData.title = todo.title
    formData.notes = todo.notes
    formData.dueDate = todo.due_date
    formData.endTime = todo.end_time
    formData.priority = todo.priority
    formData.category = normalizeCategory(todo.category)
    formData.repeat = todo.repeat
    subtasks.value = [...(todo.subtasks || [])]

    if ((todo.repeat?.type === 'daily' || todo.repeat?.type === 'weekly') && todo.due_date) {
      formData.repeatTime = dayjs(todo.due_date).format('HH:mm:ss')
    }
  } catch (error) {
    console.error('Failed to load todo:', error)
    router.push('/')
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  if (!formRef.value) return

  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  if (repeatConfigRef.value && !repeatConfigRef.value.validate()) {
    return
  }

  loading.value = true
  try {
    let dueDateToSubmit = formData.dueDate
    let endTimeToSubmit = formData.endTime

    if (isRecurringMode.value) {
      endTimeToSubmit = undefined
      dueDateToSubmit = formData.repeatTime
        ? `${dayjs().format('YYYY-MM-DD')}T${formData.repeatTime}`
        : undefined
    }

    if (isEditMode.value) {
      const updates: TodoUpdate = {
        title: formData.title,
        notes: formData.notes,
        dueDate: dueDateToSubmit,
        endTime: endTimeToSubmit,
        priority: formData.priority,
        category: normalizeCategory(formData.category),
        repeat: formData.repeat
      }
      await todoStore.updateTodo(route.params.id as string, updates)
    } else {
      const payload: TodoCreate = {
        title: formData.title,
        notes: formData.notes,
        dueDate: dueDateToSubmit,
        endTime: endTimeToSubmit,
        priority: formData.priority,
        category: normalizeCategory(formData.category),
        repeat: formData.repeat
      }
      await todoStore.createTodo(payload)
    }

    router.push('/')
  } catch (error) {
    console.error('Failed to save todo:', error)
  } finally {
    loading.value = false
  }
}

async function handleCreateSubtask() {
  if (!isEditMode.value) return

  const title = subtaskTitleInput.value.trim()
  if (!title) return

  if (subtaskDueDateInput.value && subtaskEndTimeInput.value) {
    if (new Date(subtaskEndTimeInput.value) <= new Date(subtaskDueDateInput.value)) {
      ElMessage.error('子任务结束时间必须晚于到期时间')
      return
    }
  }

  try {
    const created = await createSubtask(route.params.id as string, {
      title,
      dueDate: subtaskDueDateInput.value,
      endTime: subtaskEndTimeInput.value
    })
    subtasks.value = [...subtasks.value, created]
    subtaskTitleInput.value = ''
    subtaskDueDateInput.value = undefined
    subtaskEndTimeInput.value = undefined
  } catch (error) {
    console.error('Failed to create subtask:', error)
  }
}

async function handleDeleteSubtask(subtaskId: string) {
  if (!isEditMode.value) return
  try {
    await deleteSubtask(route.params.id as string, subtaskId)
    subtasks.value = subtasks.value.filter((item) => item.id !== subtaskId)
  } catch (error) {
    console.error('Failed to delete subtask:', error)
  }
}

function handleCancel() {
  router.push('/')
}
</script>

<style scoped>
.el-form {
  max-width: 600px;
  margin: 0 auto;
}

.subtask-manager {
  width: 100%;
  border: 1px solid var(--el-border-color-light);
  border-radius: 10px;
  padding: 12px;
}

.subtask-create-row {
  display: flex;
  gap: 8px;
  margin-bottom: 10px;
}

.subtask-create-row :deep(.el-input),
.subtask-create-row :deep(.el-date-editor) {
  flex: 1;
}

.subtask-empty {
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.subtask-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.subtask-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  padding: 8px 10px;
}

.subtask-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.subtask-title-completed {
  text-decoration: line-through;
  color: var(--el-text-color-secondary);
}

.subtask-actions {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
}

.subtask-time-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-left: 24px;
}

@media (max-width: 768px) {
  .subtask-create-row {
    flex-direction: column;
  }

  .subtask-item {
    gap: 8px;
  }
}
</style>
