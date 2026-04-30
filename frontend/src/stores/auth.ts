import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { ElMessage } from 'element-plus'

import * as authApi from '@/api/auth'
import type { User } from '@/types/auth'

const TOKEN_KEY = 'access_token'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')
  const user = ref<User | null>(null)
  const loading = ref(false)

  const isAuthenticated = computed(() => !!token.value)

  function setToken(value: string) {
    token.value = value
    localStorage.setItem(TOKEN_KEY, value)
  }

  function clearAuthState() {
    token.value = ''
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
  }

  async function login(payload: { account: string; password: string }) {
    loading.value = true
    try {
      const result = await authApi.login(payload)
      setToken(result.access_token)
      user.value = result.user
      ElMessage.success('登录成功')
    } finally {
      loading.value = false
    }
  }

  async function register(payload: { email: string; username: string; password: string }) {
    loading.value = true
    try {
      const result = await authApi.register(payload)
      setToken(result.access_token)
      user.value = result.user
      ElMessage.success('注册成功')
    } finally {
      loading.value = false
    }
  }

  async function fetchMe() {
    if (!token.value) return
    try {
      user.value = await authApi.me()
    } catch (error) {
      clearAuthState()
      throw error
    }
  }

  async function updateProfile(payload: { username: string; avatar_url?: string | null }) {
    loading.value = true
    try {
      user.value = await authApi.updateProfile(payload)
      ElMessage.success('资料已更新')
    } finally {
      loading.value = false
    }
  }

  async function changePassword(payload: { current_password: string; new_password: string }) {
    loading.value = true
    try {
      await authApi.changePassword(payload)
      ElMessage.success('密码已修改')
    } finally {
      loading.value = false
    }
  }

  function logout(showMessage = true) {
    clearAuthState()
    if (showMessage) {
      ElMessage.success('已退出登录')
    }
  }

  return {
    token,
    user,
    loading,
    isAuthenticated,
    login,
    register,
    fetchMe,
    updateProfile,
    changePassword,
    logout,
    clearAuthState
  }
})
