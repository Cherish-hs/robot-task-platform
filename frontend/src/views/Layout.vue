<template>
  <el-container class="layout">
    <el-aside width="210px" class="aside">
      <div class="brand">
        <span class="brand-logo">智</span>
        <span>智枢 · 机器人</span>
      </div>
      <el-menu :default-active="$route.path" router background-color="#102a43" text-color="#c0c4cc" active-text-color="#409eff" class="menu">
        <el-menu-item v-for="m in menus" :key="m.path" :index="m.path">
          <el-icon><component :is="m.icon" /></el-icon>
          <span>{{ m.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="title">{{ $route.meta.title }}</div>
        <div class="user">
          <el-tag :type="user.role === 'ADMIN' ? 'danger' : 'success'" size="small">
            {{ user.role === 'ADMIN' ? '管理员' : '机器人工程师' }}
          </el-tag>
          <span class="name">{{ user.realName || user.username }}</span>
          <el-button text type="primary" @click="logout">退出登录</el-button>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('user') || '{}')

const allMenus = [
  { path: '/dashboard', title: '数据概览', icon: 'DataAnalysis' },
  { path: '/robots', title: '机器人设备', icon: 'Monitor' },
  { path: '/experiments', title: '实验项目', icon: 'Collection' },
  { path: '/tasks', title: '机器人任务', icon: 'List' },
  { path: '/records', title: '执行记录', icon: 'Tickets' },
  { path: '/detections', title: '视觉检测结果', icon: 'Picture' }
]
const adminOnly = ['/robots', '/experiments']

const menus = computed(() =>
  allMenus.filter((m) => (user.role === 'ADMIN' ? true : !adminOnly.includes(m.path)))
)

async function logout() {
  try { await api.post('/auth/logout') } catch (e) { /* ignore */ }
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; }
.aside { background: #102a43; color: #fff; }
.brand { height: 60px; display: flex; align-items: center; gap: 10px; padding: 0 18px; font-size: 16px; font-weight: 600; color: #fff; border-bottom: 1px solid #1c3a57; }
.brand-logo { width: 28px; height: 28px; line-height: 28px; text-align: center; border-radius: 8px; background: #3aa6b9; font-weight: bold; }
.menu { border-right: none; }
.header { background: #fff; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #ebeef5; }
.title { font-size: 17px; font-weight: 600; color: #1f2d3d; }
.user { display: flex; align-items: center; gap: 10px; }
.name { color: #606266; }
.main { padding: 16px; background: #f5f7fa; }
</style>
