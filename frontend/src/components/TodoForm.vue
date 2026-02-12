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
import type { FormInstance, FormRules } from 'element-plus'
import type { TodoCreate, TodoUpdate, Priority, Category, RepeatConfig as RepeatConfigType } from '@/types/todo'
import { DEFAULT_CATEGORIES } from '@/types/todo'
import RepeatConfig from './RepeatConfig.vue'
import { useTodoStore } from '@/stores/todos'
import { getTodo } from '@/api/todos'

const router = useRouter()
const route = useRoute()
const todoStore = useTodoStore()

const formRef = ref<FormInstance>()
const repeatConfigRef = ref<InstanceType<typeof RepeatConfig>>()
const loading = ref(false)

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

function handleCancel() {
  router.push('/')
}
</script>

<style scoped>
.el-form {
  max-width: 600px;
  margin: 0 auto;
}
</style>
