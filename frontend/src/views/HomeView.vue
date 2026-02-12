<template>
  <div class="home-view">
    <div class="header">
      <h1>Todo 应用</h1>
      <div class="header-actions">
        <el-button type="primary" :icon="Plus" @click="handleCreate">
          新建任务
        </el-button>
        <el-button :icon="Calendar" @click="handleOpenCalendar">
          日历视图
        </el-button>
        <el-button :icon="DataAnalysis" @click="handleOpenReview">
          复盘视图
        </el-button>
        <el-button :icon="Timer" @click="toggleFocusMode">
          {{ showFocusMode ? '收起专注模式' : '专注模式' }}
        </el-button>
        <el-button :icon="isDark ? Sunny : Moon" circle @click="toggleTheme" />
      </div>
    </div>

    <FilterSortBar />
    <FocusModePanel v-if="showFocusMode" />

    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="5" animated />
    </div>

    <div v-else-if="todos.length === 0" class="empty-state">
      <el-empty description="暂无任务">
        <el-button type="primary" @click="handleCreate">创建第一个任务</el-button>
      </el-empty>
    </div>

    <div v-else class="todo-list">
      <TodoItem v-for="todo in todos" :key="todo.id" :todo="todo" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { Plus, Sunny, Moon, Calendar, Timer, DataAnalysis } from '@element-plus/icons-vue'
import TodoItem from '@/components/TodoItem.vue'
import FilterSortBar from '@/components/FilterSortBar.vue'
import FocusModePanel from '@/components/FocusModePanel.vue'
import { useTodoStore } from '@/stores/todos'

const router = useRouter()
const todoStore = useTodoStore()
const { todos, loading } = storeToRefs(todoStore)

const isDark = ref(false)
const showFocusMode = ref(false)

onMounted(async () => {
  await todoStore.clearKeyword(false)
  await todoStore.fetchTodos()
  isDark.value = localStorage.getItem('theme') === 'dark'
})

function handleCreate() {
  router.push('/todo/new')
}

function handleOpenCalendar() {
  router.push('/calendar')
}

function handleOpenReview() {
  router.push('/review')
}

function toggleFocusMode() {
  showFocusMode.value = !showFocusMode.value
}

function toggleTheme() {
  isDark.value = !isDark.value
  localStorage.setItem('theme', isDark.value ? 'dark' : 'light')

  if (isDark.value) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
}
</script>

<style scoped>
.home-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header h1 {
  font-size: 28px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.loading-container {
  padding: 24px;
}

.empty-state {
  padding: 48px 24px;
  text-align: center;
}

.todo-list {
  margin-top: 16px;
}

@media (max-width: 768px) {
  .home-view {
    padding: 16px;
  }

  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .header-actions {
    width: 100%;
    justify-content: space-between;
    flex-wrap: wrap;
  }
}
</style>
