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

    <div class="search-section">
      <el-input
        v-model="searchInput"
        placeholder="搜索标题或备注"
        clearable
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button @click="handleClearSearch">清空</el-button>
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
import { ref, watch } from 'vue'
import type { FilterBy, SortBy } from '@/types/todo'
import { FILTER_LABELS, SORT_LABELS } from '@/types/todo'
import { useTodoStore } from '@/stores/todos'
import { storeToRefs } from 'pinia'

const todoStore = useTodoStore()
const { currentFilter, currentSort, currentKeyword } = storeToRefs(todoStore)
const searchInput = ref(currentKeyword.value)

watch(currentKeyword, (keyword) => {
  searchInput.value = keyword
})

function handleFilterChange(value: FilterBy) {
  todoStore.setFilter(value)
}

function handleSortChange(value: SortBy) {
  todoStore.setSort(value)
}

function handleSearch() {
  const keyword = searchInput.value.trim()
  searchInput.value = keyword
  todoStore.setKeywordAndSearch(keyword)
}

function handleClearSearch() {
  searchInput.value = ''
  todoStore.clearKeyword()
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

.search-section {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 280px;
}

.search-section .el-input {
  min-width: 180px;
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

  .sort-section {
    width: 100%;
  }

  .search-section {
    width: 100%;
    min-width: 0;
    flex-wrap: wrap;
  }

  .search-section :deep(.el-input) {
    width: 100%;
  }

  .sort-section .el-select {
    width: 100% !important;
  }
}
</style>
