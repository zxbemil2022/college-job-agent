<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <h3>📄 我的简历</h3>
      <el-button type="primary" @click="dialogVisible = true">创建简历</el-button>
    </div>
    <el-card style="margin-top: 16px;">
      <el-table :data="resumes" stripe>
        <el-table-column prop="title" label="标题" min-width="150" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="ai_score" label="AI评分" width="100" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small">编辑</el-button>
            <el-button size="small" type="danger">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { Resume } from '@/types'

const resumes = ref<Resume[]>([])
const dialogVisible = ref(false)
</script>
