<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h1>登录</h1>
      <el-form :model="form" label-position="top" @submit.prevent="handleSubmit">
        <el-form-item label="邮箱或用户名">
          <el-input v-model="form.account" placeholder="请输入邮箱或用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-button type="primary" :loading="authStore.loading" class="submit" @click="handleSubmit">
          登录
        </el-button>
      </el-form>
      <p class="switch-link">
        还没有账号？<router-link to="/register">去注册</router-link>
      </p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({
  account: '',
  password: ''
})

async function handleSubmit() {
  await authStore.login({
    account: form.account.trim(),
    password: form.password
  })

  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
  router.push(redirect)
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.auth-card {
  width: 100%;
  max-width: 420px;
}

h1 {
  margin-bottom: 20px;
}

.submit {
  width: 100%;
  margin-top: 8px;
}

.switch-link {
  margin-top: 16px;
  text-align: center;
}
</style>
