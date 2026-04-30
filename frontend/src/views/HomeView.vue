<template>
  <div class="home-view">
    <div class="header">
      <div class="top-icon-bar">
        <el-button class="icon-btn" :icon="Plus" circle title="新建任务" @click="handleCreate" />
        <el-button class="icon-btn" :icon="Calendar" circle title="日历视图" @click="handleOpenCalendar" />
        <el-button class="icon-btn" :icon="DataAnalysis" circle title="复盘视图" @click="handleOpenReview" />
        <el-button class="icon-btn" :icon="ChatLineRound" circle title="AI 规划" @click="handleOpenAssistant" />

        <el-popover
          v-model:visible="searchVisible"
          trigger="click"
          placement="bottom-start"
          :width="320"
          popper-class="quick-search-popover"
        >
          <template #reference>
            <el-button class="icon-btn" :icon="Search" circle title="搜索任务" />
          </template>
          <div class="quick-search-box">
            <el-input
              v-model="searchInput"
              placeholder="输入标题或备注"
              clearable
              @keyup.enter="handleSearch"
            >
              <template #append>
                <el-button type="primary" @click="handleSearch">搜索</el-button>
              </template>
            </el-input>
          </div>
        </el-popover>

        <el-button
          class="icon-btn"
          :type="showFocusMode ? 'primary' : 'default'"
          :icon="Timer"
          circle
          :title="showFocusMode ? '收起专注模式' : '专注模式'"
          @click="toggleFocusMode"
        />

        <el-button class="icon-btn" :icon="isDark ? Sunny : Moon" circle title="切换主题" @click="toggleTheme" />

        <el-dropdown trigger="click" @command="handleUserCommand">
          <el-button class="user-btn" circle title="用户菜单">
            <el-avatar
              :size="28"
              :src="authStore.user?.avatar_url || undefined"
            >
              {{ (authStore.user?.username || 'U').slice(0, 1).toUpperCase() }}
            </el-avatar>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">用户中心</el-dropdown-item>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>

      <h1>Todo 应用</h1>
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
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import {
  Plus,
  Sunny,
  Moon,
  Calendar,
  Timer,
  DataAnalysis,
  Search,
  ChatLineRound,
} from '@element-plus/icons-vue'
import TodoItem from '@/components/TodoItem.vue'
import FilterSortBar from '@/components/FilterSortBar.vue'
import FocusModePanel from '@/components/FocusModePanel.vue'
import { useTodoStore } from '@/stores/todos'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const todoStore = useTodoStore()
const authStore = useAuthStore()
const { todos, loading, currentKeyword } = storeToRefs(todoStore)

const isDark = ref(false)
const showFocusMode = ref(false)
const searchVisible = ref(false)
const searchInput = ref(currentKeyword.value)

watch(currentKeyword, (keyword) => {
  searchInput.value = keyword
})

onMounted(async () => {
  if (authStore.token && !authStore.user) {
    try {
      await authStore.fetchMe()
    } catch {
      // handled by auth store
    }
  }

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

function handleOpenAssistant() {
  router.push('/assistant')
}

async function handleSearch() {
  const keyword = searchInput.value.trim()
  searchInput.value = keyword
  await todoStore.setKeywordAndSearch(keyword)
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

function handleUserCommand(command: string) {
  if (command === 'profile') {
    router.push('/profile')
    return
  }

  if (command !== 'logout') return

  authStore.logout()
  todoStore.clearState()
  router.push('/login')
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
  flex-direction: column;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 20px;
}

.top-icon-bar {
  display: flex;
  gap: 10px;
  align-items: center;
  width: 100%;
  flex-wrap: nowrap;
  overflow-x: auto;
  padding-bottom: 2px;
}

.icon-btn {
  flex: 0 0 auto;
  width: 42px;
  height: 42px;
}

.user-btn {
  margin-left: auto;
}

.header h1 {
  font-size: 28px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  margin: 0;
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

:deep(.quick-search-popover) {
  border-radius: 14px;
  padding: 12px;
}

:deep(.quick-search-popover .quick-search-box) {
  width: 260px;
}

:deep(.quick-search-popover .el-input-group__append .el-button) {
  margin: 0;
}

@media (max-width: 768px) {
  .home-view {
    padding: 16px;
  }

  .header {
    gap: 10px;
  }

  .header h1 {
    font-size: 24px;
  }

  .top-icon-bar {
    gap: 8px;
  }

  .icon-btn {
    width: 40px;
    height: 40px;
  }

  .user-btn {
    margin-left: 4px;
  }

  :deep(.quick-search-popover) {
    width: min(92vw, 320px) !important;
  }

  :deep(.quick-search-popover .quick-search-box) {
    width: 100%;
  }
}
</style>
