<template>
  <div class="planner-view">
    <div class="planner-header">
      <div>
        <p class="eyebrow">AI 助手</p>
        <h1>智能任务规划</h1>
        <p class="intro">把未来任务、截止时间和你的可用时间交给 AI，它会按优先级拆分并给出执行时段。</p>
      </div>
      <el-button @click="router.push('/')">返回首页</el-button>
    </div>

    <div class="planner-grid">
      <el-card shadow="never" class="planner-card form-card">
        <template #header>规划输入</template>

        <el-form label-position="top" @submit.prevent>
          <el-form-item label="你想让 AI 帮你安排什么？">
            <el-input
              v-model="form.message"
              type="textarea"
              :rows="8"
              placeholder="例如：这周我要完成产品原型、整理面试题、周五前交报告，请根据现有待办帮我安排每天做什么。"
            />
          </el-form-item>

          <el-form-item label="规划天数">
            <el-input-number v-model="form.planning_days" :min="1" :max="30" />
          </el-form-item>

          <el-form-item label="每天可投入时长（小时）">
            <el-input-number v-model="form.daily_focus_hours" :min="0.5" :max="16" :step="0.5" />
          </el-form-item>

          <el-form-item label="补充说明">
            <el-input
              v-model="form.availability_notes"
              type="textarea"
              :rows="4"
              placeholder="例如：周二晚上没空，周末上午效率高，工作日每天晚上 7 点后可安排。"
            />
          </el-form-item>

          <el-button type="primary" :loading="loading" @click="handlePlan">生成计划</el-button>
        </el-form>
      </el-card>

      <div class="results-column">
        <el-card v-if="plan" shadow="never" class="planner-card summary-card">
          <template #header>总体建议</template>
          <p class="summary">{{ plan.summary }}</p>
          <p class="strategy-title">排期策略</p>
          <p class="summary">{{ plan.scheduling_strategy }}</p>
        </el-card>

        <el-card v-if="plan" shadow="never" class="planner-card">
          <template #header>每日安排</template>
          <div class="session-list">
            <div v-for="(session, index) in plan.daily_plan" :key="`${session.todo_id}-${index}`" class="session-item">
              <div class="session-meta">
                <span>{{ session.date }}</span>
                <strong>{{ session.start_time }} - {{ session.end_time }}</strong>
              </div>
              <h3>{{ session.title }}</h3>
              <p>{{ session.minutes }} 分钟</p>
              <small>{{ session.rationale }}</small>
            </div>
          </div>
        </el-card>

        <el-card v-if="plan" shadow="never" class="planner-card">
          <template #header>任务拆分</template>
          <div class="task-list">
            <div v-for="task in plan.task_breakdown" :key="task.todo_id || task.title" class="task-item">
              <h3>{{ task.title }}</h3>
              <p>预计总时长：{{ task.estimated_total_minutes }} 分钟</p>
              <p>建议场次：{{ task.suggested_session_count }}</p>
              <p v-if="task.due_date">截止时间：{{ formatDate(task.due_date) }}</p>
              <small>{{ task.priority_reason }}</small>
            </div>
          </div>
        </el-card>

        <el-card v-if="plan && plan.risks.length" shadow="never" class="planner-card">
          <template #header>风险提醒</template>
          <ul class="plain-list">
            <li v-for="risk in plan.risks" :key="risk">{{ risk }}</li>
          </ul>
        </el-card>

        <el-card v-if="plan && plan.follow_up_questions.length" shadow="never" class="planner-card">
          <template #header>AI 还需要你确认</template>
          <ul class="plain-list">
            <li v-for="question in plan.follow_up_questions" :key="question">{{ question }}</li>
          </ul>
        </el-card>

        <el-empty v-if="!plan && !loading" description="生成后会在这里显示排期结果" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'
import { createAiPlan } from '@/api/ai'
import type { AiPlanningResponse } from '@/types/ai'

const router = useRouter()
const loading = ref(false)
const plan = ref<AiPlanningResponse | null>(null)
const form = reactive({
  message: '',
  planning_days: 7,
  daily_focus_hours: 3,
  availability_notes: '',
})

function formatDate(value: string) {
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

async function handlePlan() {
  if (!form.message.trim()) {
    ElMessage.warning('请先输入你的规划需求')
    return
  }

  loading.value = true
  try {
    plan.value = await createAiPlan({
      message: form.message.trim(),
      planning_days: form.planning_days,
      daily_focus_hours: form.daily_focus_hours,
      availability_notes: form.availability_notes.trim() || undefined,
    })
    ElMessage.success('AI 规划已生成')
  } catch (error) {
    console.error('Failed to create AI plan:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.planner-view {
  max-width: 1280px;
  margin: 0 auto;
  padding: 24px;
}

.planner-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 24px;
}

.eyebrow {
  margin: 0 0 8px;
  color: #0f766e;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.planner-header h1 {
  margin: 0 0 10px;
  font-size: 32px;
}

.intro {
  max-width: 720px;
  color: var(--el-text-color-regular);
  line-height: 1.6;
}

.planner-grid {
  display: grid;
  grid-template-columns: minmax(320px, 420px) minmax(0, 1fr);
  gap: 20px;
}

.planner-card {
  border-radius: 18px;
}

.form-card {
  position: sticky;
  top: 24px;
  align-self: start;
}

.results-column {
  display: grid;
  gap: 20px;
}

.summary {
  line-height: 1.7;
}

.strategy-title {
  margin: 16px 0 8px;
  font-weight: 700;
}

.session-list,
.task-list {
  display: grid;
  gap: 12px;
}

.session-item,
.task-item {
  padding: 14px 16px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(15, 118, 110, 0.08), rgba(14, 165, 233, 0.08));
}

.session-item h3,
.task-item h3 {
  margin: 8px 0 6px;
}

.session-meta {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.plain-list {
  margin: 0;
  padding-left: 18px;
  line-height: 1.8;
}

@media (max-width: 960px) {
  .planner-grid {
    grid-template-columns: 1fr;
  }

  .form-card {
    position: static;
  }
}

@media (max-width: 768px) {
  .planner-view {
    padding: 16px;
  }

  .planner-header {
    flex-direction: column;
  }

  .planner-header h1 {
    font-size: 26px;
  }
}
</style>
