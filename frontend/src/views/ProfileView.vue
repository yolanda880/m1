<template>
  <div class="profile-view">
    <div class="header">
      <el-button :icon="ArrowLeft" circle @click="goBack" />
      <h2>用户中心</h2>
    </div>

    <el-row :gutter="16">
      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>基本信息</template>

          <div class="avatar-area">
            <el-avatar :size="72" :src="profileForm.avatar_url || undefined">
              {{ (authStore.user?.username || 'U').slice(0, 1).toUpperCase() }}
            </el-avatar>
            <el-upload
              class="avatar-uploader"
              :show-file-list="false"
              :auto-upload="false"
              accept="image/*"
              :on-change="handleAvatarChange"
            >
              <el-button>选择头像</el-button>
            </el-upload>
          </div>

          <el-form label-position="top" @submit.prevent="handleUpdateProfile">
            <el-form-item label="邮箱">
              <el-input :model-value="authStore.user?.email" disabled />
            </el-form-item>
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" placeholder="请输入用户名" />
            </el-form-item>
            <el-button type="primary" :loading="authStore.loading" @click="handleUpdateProfile">
              保存资料
            </el-button>
          </el-form>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="12">
        <el-card>
          <template #header>修改密码</template>

          <el-form label-position="top" @submit.prevent="handleChangePassword">
            <el-form-item label="当前密码">
              <el-input v-model="passwordForm.current_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="确认新密码">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password />
            </el-form-item>
            <el-button type="primary" :loading="authStore.loading" @click="handleChangePassword">
              更新密码
            </el-button>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import type { UploadFile } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const profileForm = reactive({
  username: '',
  avatar_url: '' as string | null
})

const passwordForm = reactive({
  current_password: '',
  new_password: '',
  confirm_password: ''
})

onMounted(async () => {
  if (!authStore.user) {
    await authStore.fetchMe()
  }

  profileForm.username = authStore.user?.username || ''
  profileForm.avatar_url = authStore.user?.avatar_url || null
})

function goBack() {
  router.push('/')
}

async function handleUpdateProfile() {
  await authStore.updateProfile({
    username: profileForm.username.trim(),
    avatar_url: profileForm.avatar_url
  })
}

async function handleChangePassword() {
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.error('两次新密码输入不一致')
    return
  }

  await authStore.changePassword({
    current_password: passwordForm.current_password,
    new_password: passwordForm.new_password
  })

  passwordForm.current_password = ''
  passwordForm.new_password = ''
  passwordForm.confirm_password = ''
}

function handleAvatarChange(uploadFile: UploadFile) {
  const raw = uploadFile.raw
  if (!raw) return

  const reader = new FileReader()
  reader.onload = () => {
    profileForm.avatar_url = String(reader.result || '')
  }
  reader.readAsDataURL(raw)
}
</script>

<style scoped>
.profile-view {
  max-width: 1080px;
  margin: 0 auto;
  padding: 24px;
}

.header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.avatar-area {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

@media (max-width: 768px) {
  .profile-view {
    padding: 16px;
  }
}
</style>
