<template>
  <div>
    <h3>🔍 岗位搜索</h3>
    <el-card>
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="岗位/公司名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="searchForm.job_type" placeholder="全部" clearable>
            <el-option label="全职" value="full_time" />
            <el-option label="实习" value="internship" />
            <el-option label="校招" value="campus" />
          </el-select>
        </el-form-item>
        <el-form-item label="地点">
          <el-input v-model="searchForm.location" placeholder="城市" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 16px;">
      <el-table :data="jobs" stripe v-loading="loading">
        <el-table-column prop="title" label="岗位名称" min-width="180" />
        <el-table-column prop="company" label="公司" width="150" />
        <el-table-column prop="location" label="地点" width="100" />
        <el-table-column label="薪资" width="150">
          <template #default="{ row }">
            {{ row.salary_min }}k - {{ row.salary_max }}k
          </template>
        </el-table-column>
        <el-table-column prop="job_type" label="类型" width="80" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="handleApply(row)">投递</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { get } from '@/api'
import type { Job } from '@/types'
import { ElMessage } from 'element-plus'

const jobs = ref<Job[]>([])
const loading = ref(false)

const searchForm = reactive({
  keyword: '',
  job_type: '',
  location: '',
})

async function handleSearch() {
  loading.value = true
  try {
    const res = await get<{ items: Job[] }>('/jobs', searchForm)
    jobs.value = res.data.items
  } finally {
    loading.value = false
  }
}

async function handleApply(job: Job) {
  ElMessage.success(`已投递: ${job.title}`)
}
</script>
