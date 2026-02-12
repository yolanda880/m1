<template>
  <div class="repeat-config">
    <el-form-item label="重复">
      <el-radio-group :model-value="repeatType" @change="handleTypeChange">
        <el-radio label="none">不重复</el-radio>
        <el-radio label="daily">每天</el-radio>
        <el-radio label="weekly">每周</el-radio>
      </el-radio-group>
    </el-form-item>

    <el-form-item v-if="repeatType === 'weekly'" label="选择星期" required>
      <div class="weekday-selector">
        <el-check-tag
          v-for="(label, index) in WEEKDAY_LABELS"
          :key="index"
          :checked="selectedWeekdays.includes(index)"
          @change="() => toggleWeekday(index)"
        >
          {{ label }}
        </el-check-tag>
      </div>
      <div v-if="showWeekdayError" class="error-text">
        请至少选择一天
      </div>
    </el-form-item>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import type { RepeatConfig } from '@/types/todo'
import { WEEKDAY_LABELS } from '@/types/todo'

const props = defineProps<{
  modelValue?: RepeatConfig
}>()

const emit = defineEmits<{
  'update:modelValue': [value: RepeatConfig | undefined]
}>()

const repeatType = ref<string>(props.modelValue?.type || 'none')
const selectedWeekdays = ref<number[]>(props.modelValue?.weekdays || [])
const showWeekdayError = ref(false)

watch(() => props.modelValue, (newValue) => {
  if (newValue) {
    repeatType.value = newValue.type
    selectedWeekdays.value = newValue.weekdays || []
  } else {
    repeatType.value = 'none'
    selectedWeekdays.value = []
  }
})

function handleTypeChange(value: string) {
  repeatType.value = value
  showWeekdayError.value = false

  if (value === 'none') {
    // Emit explicit "none" so update payload can clear existing repeat config.
    emit('update:modelValue', { type: 'none' })
  } else if (value === 'daily') {
    emit('update:modelValue', { type: 'daily' })
  } else if (value === 'weekly') {
    // Keep existing weekdays or default to empty
    emit('update:modelValue', {
      type: 'weekly',
      weekdays: selectedWeekdays.value.length > 0 ? selectedWeekdays.value : []
    })
  }
}

function toggleWeekday(day: number) {
  const index = selectedWeekdays.value.indexOf(day)
  if (index > -1) {
    selectedWeekdays.value.splice(index, 1)
  } else {
    selectedWeekdays.value.push(day)
  }

  // Sort weekdays
  selectedWeekdays.value.sort((a, b) => a - b)

  // Validate
  if (selectedWeekdays.value.length === 0) {
    showWeekdayError.value = true
  } else {
    showWeekdayError.value = false
  }

  emit('update:modelValue', {
    type: 'weekly',
    weekdays: selectedWeekdays.value
  })
}

defineExpose({
  validate: () => {
    if (repeatType.value === 'weekly' && selectedWeekdays.value.length === 0) {
      showWeekdayError.value = true
      return false
    }
    return true
  }
})
</script>

<style scoped>
.repeat-config {
  width: 100%;
}

.weekday-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.error-text {
  color: var(--el-color-danger);
  font-size: 12px;
  margin-top: 4px;
}
</style>
