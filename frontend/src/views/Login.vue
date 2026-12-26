<template>
  <div class="login-wrap">
    <el-card class="login-card" shadow="always">
      <div class="logo">智</div>
      <h2>智枢 · 具身智能机器人任务管理系统</h2>
      <p class="sub">机器人设备 / 实验 / 任务 / 检测 统一管理</p>
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-button type="primary" class="login-btn" :loading="loading" @click="submit">登 录</el-button>
      </el-form>
      <div class="tips">
        <div>管理员：admin / admin123</div>
        <div>机器人工程师：engineer / eng123</div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

async function submit() {
  await formRef.value.validate()
  loading.value = true
  try {
    const data = await api.post('/auth/login', form)
    localStorage.setItem('token', data.token)
    localStorage.setItem('user', JSON.stringify({
      userId: data.userId, username: data.username, realName: data.realName, role: data.role
    }))
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrap {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #102a43 0%, #1f6f8b 60%, #3aa6b9 100%);
}
.login-card {
  width: 400px;
  border-radius: 12px;
  padding: 8px 12px;
  text-align: center;
}
.logo {
  width: 54px; height: 54px; line-height: 54px; margin: 4px auto 8px;
  border-radius: 14px; background: #1f6f8b; color: #fff; font-size: 26px; font-weight: bold;
}
h2 { margin: 4px 0; font-size: 19px; color: #1f2d3d; }
.sub { margin: 0 0 16px; color: #909399; font-size: 13px; }
.login-btn { width: 100%; margin-top: 6px; }
.tips { margin-top: 16px; font-size: 12px; color: #909399; text-align: left; line-height: 1.8; }
</style>
