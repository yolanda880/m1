<template>
  <div class="filter-sort-bar">
    <div class="filter-section">
      <el-radio-group :model-value="currentFilter" @change="handleFilterChange" size="default">
        <el-radio-button
          v-for="(label, value) in FILTER_LABELS"
          :key="value"
          :label="value"
        >
          {{ label }}
        </el-radio-button>
      </el-radio-group>
    </div>

    <div class="sort-section">
      <el-select
        :model-value="currentSort"
        @change="handleSortChange"
        placeholder="排序方式"
        style="width: 150px"
      >
        <el-option
          v-for="(label, value) in SORT_LABELS"
          :key="value"
          :label="label"
          :value="value"
        />
      </el-select>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { FilterBy, SortBy } from '@/types/todo'
import { FILTER_LABELS, SORT_LABELS } from '@/types/todo'
import { useTodoStore } from '@/stores/todos'
import { storeToRefs } from 'pinia'

const todoStore = useTodoStore()
const { currentFilter, currentSort } = storeToRefs(todoStore)

function handleFilterChange(value: FilterBy) {
  todoStore.setFilter(value)
}

function handleSortChange(value: SortBy) {
  todoStore.setSort(value)
}
</script>

<style scoped>
.filter-sort-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background-color: var(--el-bg-color);
  border-radius: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 16px;
}

.filter-section {
  flex: 1;
  min-width: 0;
}

.sort-section {
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .filter-sort-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-section {
    width: 100%;
  }

  .filter-section :deep(.el-radio-group) {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .filter-section :deep(.el-radio-button) {
    flex: 1 1 auto;
  }

  .filter-section :deep(.el-radio-button__inner) {
    width: 100%;
    text-align: center;
    padding-left: 10px;
    padding-right: 10px;
  }

  .sort-section {
    width: 100%;
  }

  .sort-section .el-select {
    width: 100% !important;
  }
}
</style>
