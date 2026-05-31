<template>
  <div>
    <h3>📋 投递管理</h3>
    <el-card style="margin-top: 16px;">
      <el-table :data="applications" stripe>
        <el-table-column prop="job_id" label="岗位ID" width="80" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="match_score" label="匹配度" width="100" />
        <el-table-column prop="submitted_at" label="投递时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="handleDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { Application } from '@/types'

const applications = ref<Application[]>([])

function statusTagType(status: string) {
  const map: Record<string, string> = {
    submitted: '', screening: 'warning', interview: 'primary',
    offer: 'success', rejected: 'danger',
  }
  return map[status] || 'info'
}

function handleDetail(app: Application) {
  // 查看详情
}
</script>
