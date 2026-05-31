/**
 * Vue Router 配置
 */
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/chat',
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
      meta: { title: '登录' },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/RegisterView.vue'),
      meta: { title: '注册' },
    },
    {
      path: '/chat',
      name: 'Chat',
      component: () => import('@/views/ChatView.vue'),
      meta: { title: 'AI求职助手', requiresAuth: true },
    },
    {
      path: '/jobs',
      name: 'Jobs',
      component: () => import('@/views/JobsView.vue'),
      meta: { title: '岗位搜索', requiresAuth: true },
    },
    {
      path: '/resumes',
      name: 'Resumes',
      component: () => import('@/views/ResumesView.vue'),
      meta: { title: '我的简历', requiresAuth: true },
    },
    {
      path: '/applications',
      name: 'Applications',
      component: () => import('@/views/ApplicationsView.vue'),
      meta: { title: '投递管理', requiresAuth: true },
    },
    {
      path: '/skills',
      name: 'Skills',
      component: () => import('@/views/SkillsView.vue'),
      meta: { title: 'Skill管理', requiresAuth: true },
    },
  ],
})

// 路由守卫 —— JWT鉴权
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
