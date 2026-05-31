<template>
  <el-container class="app-container">
    <!-- 侧边导航 -->
    <el-aside v-if="userStore.isLoggedIn" width="220px" class="app-sidebar">
      <div class="sidebar-header">
        <h2>🎓 求职助手</h2>
        <p class="subtitle">CollegeJobAgent</p>
      </div>
      <el-menu
        :default-active="route.path"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI助手</span>
        </el-menu-item>
        <el-menu-item index="/jobs">
          <el-icon><Search /></el-icon>
          <span>岗位搜索</span>
        </el-menu-item>
        <el-menu-item index="/resumes">
          <el-icon><Document /></el-icon>
          <span>我的简历</span>
        </el-menu-item>
        <el-menu-item index="/applications">
          <el-icon><List /></el-icon>
          <span>投递管理</span>
        </el-menu-item>
        <el-menu-item index="/skills">
          <el-icon><Setting /></el-icon>
          <span>Skill管理</span>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <span>{{ userStore.user?.username }}</span>
        <el-button type="danger" link @click="handleLogout">退出</el-button>
      </div>
    </el-aside>

    <!-- 主内容 -->
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.app-container {
  height: 100vh;
}
.app-sidebar {
  background: #001529;
  display: flex;
  flex-direction: column;
}
.sidebar-header {
  padding: 20px;
  text-align: center;
  color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.sidebar-header h2 {
  margin: 0;
  font-size: 18px;
}
.sidebar-header .subtitle {
  margin: 4px 0 0;
  font-size: 12px;
  color: rgba(255,255,255,0.5);
}
.sidebar-menu {
  flex: 1;
  border-right: none;
}
.sidebar-footer {
  padding: 16px;
  color: #fff;
  border-top: 1px solid rgba(255,255,255,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.app-main {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
