<template>
  <div class="review-view">
    <div class="header">
      <h1>&#22797;&#30424;&#35270;&#22270;</h1>
      <div class="header-actions">
        <el-button :icon="House" @click="goHome">&#36820;&#22238;&#21015;&#34920;</el-button>
        <el-button :icon="Refresh" @click="fetchData" :loading="loading">&#21047;&#26032;</el-button>
      </div>
    </div>

    <el-card class="summary-card">
      <div class="summary-grid">
        <div class="summary-item">
          <div class="summary-label">&#26412;&#21608;&#23436;&#25104;&#29575;</div>
          <div class="summary-value success">{{ completionRateText }}</div>
          <div class="summary-sub">{{ weekCompletedCount }}/{{ weekPlannedCount }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">&#26412;&#21608;&#36887;&#26399;&#29575;</div>
          <div class="summary-value danger">{{ overdueRateText }}</div>
          <div class="summary-sub">{{ weekOverdueCount }}/{{ weekPlannedCount }}</div>
        </div>
      </div>
    </el-card>

    <el-card class="panel-card">
      <template #header>
        <div class="panel-title">
          <span>&#27599;&#26085;&#23436;&#25104;&#28909;&#21147;&#22270;</span>
          <span class="subtle">&#36817; {{ heatmapDays }} &#22825;</span>
        </div>
      </template>
      <div class="heatmap-wrap">
        <div class="heatmap-grid">
          <div
            v-for="item in heatmapData"
            :key="item.date"
            class="heat-cell"
            :class="heatClass(item.count)"
            :title="`${item.date} | ${item.count}`"
          />
        </div>
        <div class="legend">
          <span class="subtle">&#23569;</span>
          <div class="legend-cell c0"></div>
          <div class="legend-cell c1"></div>
          <div class="legend-cell c2"></div>
          <div class="legend-cell c3"></div>
          <div class="legend-cell c4"></div>
          <span class="subtle">&#22810;</span>
        </div>
      </div>
    </el-card>

    <el-card class="panel-card">
      <template #header>
        <div class="panel-title">
          <span>&#19987;&#27880;&#26102;&#38271;&#36235;&#21183;</span>
          <el-radio-group v-model="focusRange" size="small">
            <el-radio-button v-for="opt in focusRangeOptions" :key="opt.value" :label="opt.value">
              {{ opt.label }}
            </el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <div class="trend-wrap">
        <div class="trend-bars">
          <div
            v-for="item in focusTrendData"
            :key="item.date"
            class="trend-item"
            :title="`${item.date} | ${item.minutes}`"
          >
            <div class="bar-wrap">
              <div class="bar" :style="{ height: `${barHeight(item.minutes)}%` }"></div>
            </div>
            <div class="bar-label">{{ item.shortLabel }}</div>
          </div>
        </div>
        <div class="trend-summary subtle">
          {{ focusRange === 7 ? '\u8fd1 7 \u5929' : '\u8fd1 30 \u5929' }}&#xff1a;{{ focusTotalMinutes }} &#20998;&#38047;
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import dayjs from 'dayjs'
import { useRouter } from 'vue-router'
import { House, Refresh } from '@element-plus/icons-vue'
import type { Todo } from '@/types/todo'
import { getTodos } from '@/api/todos'
import { getFocusSessions } from '@/api/focus'

interface FocusSession {
  completedAt: string
  durationSeconds: number
}

const heatmapDays = 84

const router = useRouter()
const loading = ref(false)
const todos = ref<Todo[]>([])
const focusSessions = ref<FocusSession[]>([])
const focusRange = ref<7 | 30>(7)
const focusRangeOptions = [
  { label: '7 \u5929', value: 7 },
  { label: '30 \u5929', value: 30 }
]

function goHome() {
  router.push('/')
}

function weekStart() {
  const now = dayjs()
  return now.startOf('day').subtract((now.day() + 6) % 7, 'day')
}

const weekEnd = computed(() => weekStart().add(7, 'day'))

const weekPlannedTodos = computed(() => {
  const start = weekStart()
  const end = weekEnd.value

  return todos.value.filter((todo) => {
    const repeatType = todo.repeat?.type
    if (repeatType === 'daily' || repeatType === 'weekly') return false

    if (todo.due_date) {
      const due = dayjs(todo.due_date)
      return (due.isSame(start) || due.isAfter(start)) && due.isBefore(end)
    }

    const created = dayjs(todo.created_at)
    return (created.isSame(start) || created.isAfter(start)) && created.isBefore(end)
  })
})

const weekPlannedCount = computed(() => weekPlannedTodos.value.length)

const weekCompletedCount = computed(() => {
  return weekPlannedTodos.value.filter((todo) => Boolean(todo.completed)).length
})

const weekOverdueCount = computed(() => {
  const now = dayjs()
  return weekPlannedTodos.value.filter((todo) => {
    if (!todo.due_date) return false
    return dayjs(todo.due_date).isBefore(now) && !todo.completed
  }).length
})

const completionRateText = computed(() => {
  if (weekPlannedCount.value === 0) return '0%'
  const ratio = (weekCompletedCount.value / weekPlannedCount.value) * 100
  return `${Math.round(ratio)}%`
})

const overdueRateText = computed(() => {
  if (weekPlannedCount.value === 0) return '0%'
  const ratio = (weekOverdueCount.value / weekPlannedCount.value) * 100
  return `${Math.round(ratio)}%`
})

const heatmapData = computed(() => {
  const end = dayjs().startOf('day')
  const start = end.subtract(heatmapDays - 1, 'day')
  const map = new Map<string, number>()

  todos.value.forEach((todo) => {
    if (!todo.completed_at) return
    const key = dayjs(todo.completed_at).format('YYYY-MM-DD')
    map.set(key, (map.get(key) || 0) + 1)
  })

  const data: Array<{ date: string; count: number }> = []
  for (let i = 0; i < heatmapDays; i += 1) {
    const d = start.add(i, 'day')
    const key = d.format('YYYY-MM-DD')
    data.push({ date: key, count: map.get(key) || 0 })
  }
  return data
})

function heatClass(count: number) {
  if (count >= 6) return 'c4'
  if (count >= 4) return 'c3'
  if (count >= 2) return 'c2'
  if (count >= 1) return 'c1'
  return 'c0'
}

const focusTrendData = computed(() => {
  const days = focusRange.value
  const end = dayjs().startOf('day')
  const start = end.subtract(days - 1, 'day')
  const map = new Map<string, number>()

  focusSessions.value.forEach((session) => {
    const key = dayjs(session.completedAt).format('YYYY-MM-DD')
    const mins = Math.floor(session.durationSeconds / 60)
    map.set(key, (map.get(key) || 0) + mins)
  })

  const rows: Array<{ date: string; shortLabel: string; minutes: number }> = []
  for (let i = 0; i < days; i += 1) {
    const d = start.add(i, 'day')
    const key = d.format('YYYY-MM-DD')
    rows.push({
      date: key,
      shortLabel: days === 7 ? d.format('MM/DD') : d.format('DD'),
      minutes: map.get(key) || 0
    })
  }
  return rows
})

const focusMaxMinutes = computed(() => {
  return Math.max(1, ...focusTrendData.value.map((item) => item.minutes))
})

const focusTotalMinutes = computed(() => {
  return focusTrendData.value.reduce((sum, item) => sum + item.minutes, 0)
})

function barHeight(minutes: number) {
  return Math.round((minutes / focusMaxMinutes.value) * 100)
}

async function fetchData() {
  loading.value = true
  try {
    todos.value = await getTodos('all', 'createdAt')
    const rows = await getFocusSessions(30)
    focusSessions.value = rows.map((row) => ({
      completedAt: row.completed_at,
      durationSeconds: row.duration_seconds
    }))
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>

<style scoped>
.review-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.header h1 {
  font-size: 28px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.summary-card,
.panel-card {
  margin-bottom: 16px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.summary-item {
  border: 1px solid var(--el-border-color-light);
  border-radius: 10px;
  padding: 14px;
}

.summary-label {
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.summary-value {
  margin-top: 4px;
  font-size: 30px;
  font-weight: 700;
}

.summary-value.success {
  color: var(--el-color-success);
}

.summary-value.danger {
  color: var(--el-color-danger);
}

.summary-sub {
  margin-top: 4px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.panel-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.subtle {
  color: var(--el-text-color-secondary);
  font-size: 12px;
}

.heatmap-wrap {
  overflow-x: auto;
}

.heatmap-grid {
  min-width: 700px;
  display: grid;
  grid-template-columns: repeat(28, 1fr);
  gap: 6px;
}

.heat-cell {
  width: 100%;
  aspect-ratio: 1 / 1;
  border-radius: 4px;
}

.c0 {
  background: var(--el-fill-color-light);
}

.c1 {
  background: rgba(64, 158, 255, 0.2);
}

.c2 {
  background: rgba(64, 158, 255, 0.4);
}

.c3 {
  background: rgba(64, 158, 255, 0.65);
}

.c4 {
  background: rgba(64, 158, 255, 0.9);
}

.legend {
  margin-top: 10px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.legend-cell {
  width: 14px;
  height: 14px;
  border-radius: 3px;
}

.trend-wrap {
  overflow-x: auto;
}

.trend-bars {
  min-width: 760px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(14px, 1fr));
  align-items: end;
  gap: 8px;
  height: 220px;
  padding: 8px 0;
}

.trend-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.bar-wrap {
  height: 170px;
  display: flex;
  align-items: end;
}

.bar {
  width: 12px;
  border-radius: 6px 6px 0 0;
  background: linear-gradient(180deg, #5aa8ff 0%, #2f7ee5 100%);
  min-height: 4px;
}

.bar-label {
  font-size: 11px;
  color: var(--el-text-color-secondary);
}

.trend-summary {
  margin-top: 6px;
}

@media (max-width: 768px) {
  .review-view {
    padding: 16px;
  }

  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .header-actions {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .header-actions :deep(.el-button) {
    width: 100%;
    margin: 0;
  }

  .panel-title {
    flex-direction: column;
    align-items: flex-start;
  }

  .heatmap-grid {
    min-width: 560px;
  }

  .trend-bars {
    min-width: 560px;
    gap: 6px;
  }
}
</style>
