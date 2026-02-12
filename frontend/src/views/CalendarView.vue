<template>
  <div class="calendar-view">
    <div class="header">
      <h1>任务日历视图</h1>
      <div class="header-actions">
        <el-button :icon="House" @click="goHome">返回列表</el-button>
        <el-button :icon="Refresh" @click="fetchData" :loading="loading">刷新</el-button>
      </div>
    </div>

    <div class="month-toolbar">
      <el-button :icon="ArrowLeft" circle @click="changeMonth(-1)" />
      <h2>{{ monthLabel }}</h2>
      <el-button :icon="ArrowRight" circle @click="changeMonth(1)" />
      <el-button link type="primary" @click="goCurrentMonth">回到本月</el-button>
    </div>

    <el-card class="summary-card">
      <div class="summary-grid">
        <div class="summary-item">
          <div class="summary-label">总任务数</div>
          <div class="summary-value">{{ todos.length }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">本月任务实例</div>
          <div class="summary-value">{{ monthStats.total }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">本月已完成</div>
          <div class="summary-value done">{{ monthStats.completed }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">本月未完成</div>
          <div class="summary-value pending">{{ monthStats.pending }}</div>
        </div>
      </div>
    </el-card>

    <el-card>
      <div class="week-row">
        <div v-for="label in weekLabels" :key="label" class="week-cell">{{ label }}</div>
      </div>

      <div class="grid">
        <div
          v-for="cell in monthCells"
          :key="cell.key"
          class="day-wrapper"
          :class="{ 'is-empty': !cell.date }"
        >
          <template v-if="cell.date">
            <div class="day-card" :class="getDensityClass(cell.total)" @click="openDayDrawer(cell)">
              <div class="day-top">
                <span class="day-number">{{ cell.day }}</span>
                <span v-if="cell.total > 0" class="day-total">{{ cell.total }}</span>
              </div>

              <div class="day-bottom" v-if="cell.statusCompleted + cell.statusPending > 0">
                <span class="done-count">完 {{ cell.statusCompleted }}</span>
                <span class="pending-count">待 {{ cell.statusPending }}</span>
              </div>

              <div class="task-list" v-if="cell.tasks.length > 0">
                <div v-for="task in cell.tasks.slice(0, 3)" :key="task.instanceKey" class="task-item">
                  <span
                    v-if="!task.isRecurring"
                    class="task-dot"
                    :class="{ done: task.completed }"
                  ></span>
                  <span class="task-name" :class="{ completed: !task.isRecurring && task.completed }">
                    {{ task.title }}
                  </span>
                  <span v-if="task.time" class="task-time">{{ task.time }}</span>
                </div>
                <div v-if="cell.tasks.length > 3" class="more-tasks">
                  +{{ cell.tasks.length - 3 }} 更多任务
                </div>
              </div>
            </div>
          </template>
        </div>
      </div>
    </el-card>

    <el-drawer v-model="drawerVisible" :title="drawerTitle" size="420px">
      <div v-if="selectedTasks.length === 0" class="drawer-empty">
        <el-empty description="当天没有任务" />
      </div>
      <div v-else class="drawer-list">
        <div v-for="task in selectedTasks" :key="task.instanceKey" class="drawer-item">
          <div class="drawer-item-main">
            <span class="drawer-title">{{ task.title }}</span>
            <span v-if="task.time" class="drawer-time">{{ task.time }}</span>
          </div>
          <div v-if="!task.isRecurring" class="drawer-status">
            <el-tag :type="task.completed ? 'success' : 'info'" size="small">
              {{ task.completed ? '已完成' : '未完成' }}
            </el-tag>
          </div>
          <div v-else class="drawer-status recurring-status">重复任务不显示完成状态</div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import dayjs from 'dayjs'
import { useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight, House, Refresh } from '@element-plus/icons-vue'
import type { Todo } from '@/types/todo'
import { getTodos } from '@/api/todos'

interface DayTask {
  instanceKey: string
  id: string
  title: string
  completed: boolean
  isRecurring: boolean
  time: string
}

const router = useRouter()
const loading = ref(false)
const todos = ref<Todo[]>([])
const currentMonth = ref(dayjs().startOf('month'))
const drawerVisible = ref(false)
const drawerTitle = ref('')
const selectedTasks = ref<DayTask[]>([])

const weekLabels = ['一', '二', '三', '四', '五', '六', '日']

function toDateKey(date: dayjs.Dayjs): string {
  return date.format('YYYY-MM-DD')
}

function toMondayBasedWeekday(date: dayjs.Dayjs): number {
  return (date.day() + 6) % 7
}

function startsOnOrBefore(todo: Todo, date: dayjs.Dayjs): boolean {
  if (!todo.due_date) return true
  const start = dayjs(todo.due_date).startOf('day')
  return start.valueOf() <= date.startOf('day').valueOf()
}

function isTodoOnDate(todo: Todo, date: dayjs.Dayjs): boolean {
  const repeatType = todo.repeat?.type || 'none'

  if (repeatType === 'daily') {
    return startsOnOrBefore(todo, date)
  }

  if (repeatType === 'weekly') {
    const weekdays = todo.repeat?.weekdays || []
    if (weekdays.length === 0) return false
    if (!startsOnOrBefore(todo, date)) return false
    return weekdays.includes(toMondayBasedWeekday(date))
  }

  if (!todo.due_date) return false
  return dayjs(todo.due_date).isSame(date, 'day')
}

function isTodoCompletedOnDate(todo: Todo, date: dayjs.Dayjs): boolean {
  const repeatType = todo.repeat?.type || 'none'

  if (repeatType === 'daily' || repeatType === 'weekly') {
    if (!todo.completed_at) return false
    return dayjs(todo.completed_at).isSame(date, 'day')
  }

  return todo.completed
}

const monthLabel = computed(() => currentMonth.value.format('YYYY 年 MM 月'))

const monthCells = computed(() => {
  const firstDay = currentMonth.value.startOf('month')
  const daysInMonth = currentMonth.value.daysInMonth()
  const firstWeekday = (firstDay.day() + 6) % 7

  const cells: Array<{
    key: string
    date: dayjs.Dayjs | null
    day: number
    total: number
    completed: number
    pending: number
    statusTotal: number
    statusCompleted: number
    statusPending: number
    tasks: DayTask[]
  }> = []

  for (let i = 0; i < firstWeekday; i += 1) {
    cells.push({
      key: `empty-${i}`,
      date: null,
      day: 0,
      total: 0,
      completed: 0,
      pending: 0,
      statusTotal: 0,
      statusCompleted: 0,
      statusPending: 0,
      tasks: []
    })
  }

  for (let day = 1; day <= daysInMonth; day += 1) {
    const date = currentMonth.value.date(day)
    const tasksForDay: DayTask[] = todos.value
      .filter((todo) => isTodoOnDate(todo, date))
      .map((todo) => ({
        instanceKey: `${todo.id}-${toDateKey(date)}`,
        id: todo.id,
        title: todo.title,
        completed: isTodoCompletedOnDate(todo, date),
        isRecurring: todo.repeat?.type === 'daily' || todo.repeat?.type === 'weekly',
        time: todo.due_date ? dayjs(todo.due_date).format('HH:mm') : ''
      }))

    const completed = tasksForDay.filter((task) => task.completed).length
    const statusTasks = tasksForDay.filter((task) => !task.isRecurring)
    const statusTotal = statusTasks.length
    const statusCompleted = statusTasks.filter((task) => task.completed).length
    const statusPending = statusTotal - statusCompleted

    cells.push({
      key: toDateKey(date),
      date,
      day,
      total: tasksForDay.length,
      completed,
      pending: tasksForDay.length - completed,
      statusTotal,
      statusCompleted,
      statusPending,
      tasks: tasksForDay
    })
  }

  while (cells.length % 7 !== 0) {
    cells.push({
      key: `tail-${cells.length}`,
      date: null,
      day: 0,
      total: 0,
      completed: 0,
      pending: 0,
      statusTotal: 0,
      statusCompleted: 0,
      statusPending: 0,
      tasks: []
    })
  }

  return cells
})

const monthStats = computed(() => {
  const stats = monthCells.value.reduce(
    (acc, cell) => {
      acc.total += cell.total
      acc.statusTotal += cell.statusTotal
      acc.completed += cell.statusCompleted
      return acc
    },
    { total: 0, statusTotal: 0, completed: 0 }
  )

  return {
    total: stats.total,
    completed: stats.completed,
    pending: stats.statusTotal - stats.completed
  }
})

async function fetchData() {
  loading.value = true
  try {
    todos.value = await getTodos('all', 'dueDate')
  } finally {
    loading.value = false
  }
}

function changeMonth(offset: number) {
  currentMonth.value = currentMonth.value.add(offset, 'month').startOf('month')
}

function goCurrentMonth() {
  currentMonth.value = dayjs().startOf('month')
}

function goHome() {
  router.push('/')
}

function getDensityClass(count: number) {
  if (count >= 4) return 'd-4'
  if (count === 3) return 'd-3'
  if (count === 2) return 'd-2'
  if (count === 1) return 'd-1'
  return 'd-0'
}

function openDayDrawer(cell: { date: dayjs.Dayjs | null; tasks: DayTask[] }) {
  if (!cell.date) return
  drawerTitle.value = `${cell.date.format('YYYY-MM-DD')} 任务详情`
  selectedTasks.value = [...cell.tasks]
  drawerVisible.value = true
}

onMounted(fetchData)
</script>

<style scoped>
.calendar-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  font-size: 28px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.month-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.month-toolbar h2 {
  min-width: 160px;
  font-size: 20px;
}

.summary-card {
  margin-bottom: 16px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.summary-item {
  padding: 12px;
  border-radius: 10px;
  background: var(--el-fill-color-light);
}

.summary-label {
  font-size: 13px;
  color: var(--el-text-color-secondary);
  margin-bottom: 6px;
}

.summary-value {
  font-size: 24px;
  font-weight: 700;
}

.summary-value.done {
  color: var(--el-color-success);
}

.summary-value.pending {
  color: var(--el-color-warning);
}

.week-row {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 8px;
}

.week-cell {
  text-align: center;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 8px;
}

.day-wrapper {
  min-height: 128px;
}

.day-wrapper.is-empty {
  background: transparent;
}

.day-card {
  height: 100%;
  border: 1px solid var(--el-border-color);
  border-radius: 10px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  cursor: pointer;
}

.day-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.day-number {
  font-size: 14px;
  font-weight: 600;
}

.day-total {
  min-width: 22px;
  height: 22px;
  border-radius: 999px;
  text-align: center;
  line-height: 22px;
  font-size: 12px;
  color: #fff;
  background: var(--el-color-primary);
}

.day-bottom {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
}

.done-count {
  color: var(--el-color-success);
}

.pending-count {
  color: var(--el-color-warning);
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.task-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--el-color-warning);
  flex-shrink: 0;
}

.task-dot.done {
  background: var(--el-color-success);
}

.task-name {
  font-size: 12px;
  color: var(--el-text-color-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.task-name.completed {
  text-decoration: line-through;
  color: var(--el-text-color-secondary);
}

.task-time {
  font-size: 11px;
  color: var(--el-text-color-secondary);
  margin-left: auto;
  flex-shrink: 0;
}

.more-tasks {
  font-size: 12px;
  color: var(--el-color-primary);
}

.drawer-empty {
  padding-top: 20px;
}

.drawer-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.drawer-item {
  border: 1px solid var(--el-border-color);
  border-radius: 10px;
  padding: 12px;
  background: var(--el-bg-color-page);
}

.drawer-item-main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.drawer-title {
  font-size: 14px;
  font-weight: 500;
  color: var(--el-text-color-primary);
}

.drawer-time {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

.drawer-status {
  margin-top: 8px;
}

.recurring-status {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

.d-0 {
  background: var(--el-bg-color-overlay);
}

.d-1 {
  background: rgba(64, 158, 255, 0.08);
}

.d-2 {
  background: rgba(64, 158, 255, 0.16);
}

.d-3 {
  background: rgba(64, 158, 255, 0.24);
}

.d-4 {
  background: rgba(64, 158, 255, 0.32);
}

@media (max-width: 900px) {
  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .day-wrapper {
    min-height: 112px;
  }
}

@media (max-width: 768px) {
  .calendar-view {
    padding: 16px;
  }

  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .month-toolbar {
    flex-wrap: wrap;
  }
}
</style>
