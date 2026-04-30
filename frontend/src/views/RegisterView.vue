<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h1>注册</h1>
      <el-form :model="form" label-position="top" @submit.prevent="handleSubmit">
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="至少 6 位" />
        </el-form-item>
        <el-button type="primary" :loading="authStore.loading" class="submit" @click="handleSubmit">
          注册
        </el-button>
      </el-form>
      <p class="switch-link">
        已有账号？<router-link to="/login">去登录</router-link>
      </p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()

const form = reactive({
  email: '',
  username: '',
  password: ''
})

async function handleSubmit() {
  await authStore.register({
    email: form.email.trim(),
    username: form.username.trim(),
    password: form.password
  })
  router.push('/')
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
