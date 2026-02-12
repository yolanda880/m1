<template>
  <div class="todo-form-view">
    <div class="form-header">
      <el-button :icon="ArrowLeft" @click="handleBack" circle />
      <h2>{{ isEditMode ? '编辑任务' : '新建任务' }}</h2>
    </div>

    <el-card>
      <TodoForm />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import TodoForm from '@/components/TodoForm.vue'

const router = useRouter()
const route = useRoute()

const isEditMode = computed(() => !!route.params.id)

function handleBack() {
  router.push('/')
}
</script>

<style scoped>
.todo-form-view {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px;
}

.form-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.form-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

@media (max-width: 768px) {
  .todo-form-view {
    padding: 16px;
  }
}
</style>
