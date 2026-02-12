<template>
  <el-card class="focus-mode-panel" shadow="never">
    <div class="panel-header">
      <div>
        <h3>&#19987;&#27880;&#27169;&#24335;</h3>
        <p>&#30058;&#33540;&#38047;&#35745;&#26102; + &#26412;&#21608;&#19987;&#27880;&#32479;&#35745;</p>
      </div>
      <el-tag :type="mode === 'focus' ? 'danger' : 'success'" effect="dark">
        {{ mode === 'focus' ? '\u4e13\u6ce8\u4e2d' : '\u4f11\u606f\u4e2d' }}
      </el-tag>
    </div>

    <div class="duration-config">
      <div class="config-item">
        <span>&#19987;&#27880;&#26102;&#38271;&#65288;&#20998;&#38047;&#65289;</span>
        <el-input-number
          v-model="focusMinutes"
          :min="1"
          :max="180"
          :step="1"
          :disabled="isRunning"
        />
      </div>
      <div class="config-item">
        <span>&#20241;&#24687;&#26102;&#38271;&#65288;&#20998;&#38047;&#65289;</span>
        <el-input-number
          v-model="breakMinutes"
          :min="1"
          :max="60"
          :step="1"
          :disabled="isRunning"
        />
      </div>
    </div>

    <div class="timer-area">
      <div class="countdown">{{ formattedTime }}</div>
      <el-progress :percentage="progressPercent" :stroke-width="10" />
      <div class="timer-actions">
        <el-button v-if="!isRunning" type="primary" @click="startTimer">
          &#24320;&#22987;
        </el-button>
        <el-button v-else type="warning" @click="pauseTimer">
          &#26242;&#20572;
        </el-button>
        <el-button @click="resetTimer">&#37325;&#32622;</el-button>
        <el-button @click="skipCurrentSession">
          &#36339;&#36807;&#24403;&#21069;&#38454;&#27573;
        </el-button>
      </div>
    </div>

    <div class="stats-area">
      <h4>&#26412;&#21608;&#19987;&#27880;&#32479;&#35745;</h4>
      <div class="stats-grid">
        <div class="stat-card">
          <span class="stat-label">&#32047;&#35745;&#19987;&#27880;</span>
          <span class="stat-value">{{ weeklyTotalText }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">&#127813;</span>
          <span class="stat-value">{{ weeklySessions.length }}</span>
        </div>
      </div>

      <div class="daily-list">
        <div v-for="item in weeklyBreakdown" :key="item.key" class="daily-item">
          <span>{{ item.label }}</span>
          <span>{{ item.text }}</span>
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

type TimerMode = 'focus' | 'break'

interface FocusSession {
  completedAt: string
  durationSeconds: number
}

const STORAGE_KEY = 'focus_sessions_v1'

const mode = ref<TimerMode>('focus')
const focusMinutes = ref(25)
const breakMinutes = ref(5)
const isRunning = ref(false)
const remainingSeconds = ref(focusMinutes.value * 60)
const currentSessionTargetSeconds = ref(focusMinutes.value * 60)

let timer: ReturnType<typeof setInterval> | null = null
const sessions = ref<FocusSession[]>([])

const modeTotalSeconds = computed(() => {
  return mode.value === 'focus' ? focusMinutes.value * 60 : breakMinutes.value * 60
})

const formattedTime = computed(() => {
  const mins = Math.floor(remainingSeconds.value / 60)
  const secs = remainingSeconds.value % 60
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
})

const progressPercent = computed(() => {
  const total = Math.max(currentSessionTargetSeconds.value, 1)
  const completed = total - remainingSeconds.value
  return Math.max(0, Math.min(100, Math.round((completed / total) * 100)))
})

watch([focusMinutes, breakMinutes], () => {
  if (isRunning.value) return
  currentSessionTargetSeconds.value = modeTotalSeconds.value
  remainingSeconds.value = modeTotalSeconds.value
})

function getWeekStart(date: Date): Date {
  const d = new Date(date)
  d.setHours(0, 0, 0, 0)
  const day = d.getDay()
  const diff = day === 0 ? -6 : 1 - day
  d.setDate(d.getDate() + diff)
  return d
}

function loadSessions() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) {
      sessions.value = []
      return
    }
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) {
      sessions.value = []
      return
    }
    sessions.value = parsed.filter((item) => {
      return item && typeof item.completedAt === 'string' && typeof item.durationSeconds === 'number'
    })
  } catch {
    sessions.value = []
  }
}

function persistSessions() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions.value))
}

function saveFocusSession(durationSeconds: number) {
  sessions.value.push({
    completedAt: new Date().toISOString(),
    durationSeconds
  })
  persistSessions()
}

const weeklySessions = computed(() => {
  const now = new Date()
  const start = getWeekStart(now)
  const end = new Date(start)
  end.setDate(end.getDate() + 7)
  return sessions.value.filter((session) => {
    const dt = new Date(session.completedAt)
    return dt >= start && dt < end
  })
})

const weeklyTotalSeconds = computed(() => {
  return weeklySessions.value.reduce((sum, session) => sum + session.durationSeconds, 0)
})

const weeklyTotalText = computed(() => {
  const totalMins = Math.floor(weeklyTotalSeconds.value / 60)
  const hours = Math.floor(totalMins / 60)
  const mins = totalMins % 60
  return `${hours} \u5c0f\u65f6 ${mins} \u5206\u949f`
})

const weeklyBreakdown = computed(() => {
  const labels = [
    '\u5468\u4e00',
    '\u5468\u4e8c',
    '\u5468\u4e09',
    '\u5468\u56db',
    '\u5468\u4e94',
    '\u5468\u516d',
    '\u5468\u65e5'
  ]
  const start = getWeekStart(new Date())
  return labels.map((label, idx) => {
    const dayStart = new Date(start)
    dayStart.setDate(start.getDate() + idx)
    const dayEnd = new Date(dayStart)
    dayEnd.setDate(dayEnd.getDate() + 1)

    const seconds = weeklySessions.value
      .filter((session) => {
        const dt = new Date(session.completedAt)
        return dt >= dayStart && dt < dayEnd
      })
      .reduce((sum, session) => sum + session.durationSeconds, 0)

    const mins = Math.floor(seconds / 60)
    return {
      key: `${dayStart.toISOString()}-${label}`,
      label,
      text: mins > 0 ? `${mins} \u5206\u949f` : `0 \u5206\u949f`
    }
  })
})

function clearTimer() {
  if (!timer) return
  clearInterval(timer)
  timer = null
}

function switchMode(nextMode?: TimerMode) {
  mode.value = nextMode ?? (mode.value === 'focus' ? 'break' : 'focus')
  currentSessionTargetSeconds.value = modeTotalSeconds.value
  remainingSeconds.value = modeTotalSeconds.value
}

function completeCurrentSession() {
  if (mode.value === 'focus') {
    saveFocusSession(currentSessionTargetSeconds.value)
    ElMessage.success('\u672c\u6b21\u4e13\u6ce8\u5df2\u5b8c\u6210\uff0c\u5f00\u59cb\u4f11\u606f')
    switchMode('break')
  } else {
    ElMessage.success('\u4f11\u606f\u7ed3\u675f\uff0c\u5f00\u59cb\u4e0b\u4e00\u8f6e\u4e13\u6ce8')
    switchMode('focus')
  }
}

function startTimer() {
  if (isRunning.value) return
  isRunning.value = true

  if (remainingSeconds.value <= 0) {
    currentSessionTargetSeconds.value = modeTotalSeconds.value
    remainingSeconds.value = modeTotalSeconds.value
  } else if (remainingSeconds.value > currentSessionTargetSeconds.value) {
    currentSessionTargetSeconds.value = remainingSeconds.value
  }

  timer = setInterval(() => {
    if (remainingSeconds.value > 0) {
      remainingSeconds.value -= 1
      return
    }
    completeCurrentSession()
  }, 1000)
}

function pauseTimer() {
  isRunning.value = false
  clearTimer()
}

function resetTimer() {
  isRunning.value = false
  clearTimer()
  currentSessionTargetSeconds.value = modeTotalSeconds.value
  remainingSeconds.value = modeTotalSeconds.value
}

function skipCurrentSession() {
  if (mode.value === 'focus') {
    ElMessage.info('\u5df2\u8df3\u8fc7\u672c\u8f6e\u4e13\u6ce8\uff0c\u8fdb\u5165\u4f11\u606f')
    switchMode('break')
  } else {
    ElMessage.info('\u5df2\u8df3\u8fc7\u4f11\u606f\uff0c\u8fdb\u5165\u4e13\u6ce8')
    switchMode('focus')
  }
}

onMounted(() => {
  loadSessions()
})

onBeforeUnmount(() => {
  clearTimer()
})
</script>

<style scoped>
.focus-mode-panel {
  margin-top: 16px;
  border-radius: 12px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.panel-header h3 {
  margin: 0;
  font-size: 18px;
}

.panel-header p {
  margin: 4px 0 0;
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.duration-config {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.config-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border: 1px solid var(--el-border-color-light);
  border-radius: 10px;
  padding: 10px 12px;
}

.config-item span {
  font-size: 14px;
}

.timer-area {
  margin-top: 16px;
  border: 1px solid var(--el-border-color-light);
  border-radius: 10px;
  padding: 14px;
}

.countdown {
  text-align: center;
  font-size: 44px;
  line-height: 1;
  font-weight: 700;
  margin-bottom: 12px;
}

.timer-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.stats-area {
  margin-top: 16px;
}

.stats-area h4 {
  margin: 0 0 10px;
  font-size: 15px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.stat-card {
  border: 1px solid var(--el-border-color-light);
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stat-label {
  color: var(--el-text-color-secondary);
  font-size: 12px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
}

.daily-list {
  margin-top: 10px;
  border-top: 1px dashed var(--el-border-color);
  padding-top: 8px;
}

.daily-item {
  display: flex;
  justify-content: space-between;
  padding: 5px 0;
  font-size: 13px;
}

@media (max-width: 768px) {
  .duration-config {
    grid-template-columns: 1fr;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .countdown {
    font-size: 36px;
  }
}
</style>
