import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '数据概览' } },
      { path: 'robots', component: () => import('../views/Robots.vue'), meta: { title: '机器人设备', roles: ['ADMIN'] } },
      { path: 'experiments', component: () => import('../views/Experiments.vue'), meta: { title: '实验项目', roles: ['ADMIN'] } },
      { path: 'tasks', component: () => import('../views/Tasks.vue'), meta: { title: '机器人任务' } },
      { path: 'records', component: () => import('../views/Records.vue'), meta: { title: '执行记录' } },
      { path: 'detections', component: () => import('../views/Detections.vue'), meta: { title: '视觉检测结果' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path === '/login') return next()
  if (!token) return next('/login')
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  if (to.meta.roles && !to.meta.roles.includes(user.role)) {
    return next('/dashboard')
  }
  next()
})

export default router
