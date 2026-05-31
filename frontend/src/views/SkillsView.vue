<template>
  <div>
    <h3>🔌 Skill 管理系统 —— 热插拔架构</h3>
    <p style="color: #666;">CollegeJobAgent 内置 13 个可热插拔 Skill，按需组合调用</p>

    <!-- 分类统计 -->
    <el-row :gutter="16" style="margin: 16px 0;">
      <el-col :span="8" v-for="cat in categories" :key="cat.key">
        <el-card shadow="hover">
          <div style="text-align: center;">
            <h2 style="margin: 0; color: #409eff;">{{ cat.count }}</h2>
            <p style="color: #999;">{{ cat.name }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Skill 卡片列表 -->
    <el-row :gutter="16">
      <el-col :span="8" v-for="skill in skills" :key="skill.name" style="margin-bottom: 16px;">
        <el-card shadow="hover" class="skill-card">
          <template #header>
            <div class="skill-header">
              <span class="skill-name">{{ skill.display_name }}</span>
              <el-tag size="small" :type="categoryTagType(skill.category)">
                {{ categoryLabel(skill.category) }}
              </el-tag>
            </div>
          </template>
          <p class="skill-desc">{{ skill.description }}</p>
          <div class="skill-tags">
            <el-tag size="small" v-for="tag in skill.tags" :key="tag" style="margin-right: 4px;">
              {{ tag }}
            </el-tag>
          </div>
          <div class="skill-footer">
            <span class="skill-version">v{{ skill.version }}</span>
            <span class="skill-status" :class="skill.status">{{ skill.status }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { get } from '@/api'
import type { SkillMeta } from '@/types'

const skills = ref<SkillMeta[]>([])

const categories = [
  { key: 'basic', name: '基础Skill（复用原有）', count: 5 },
  { key: 'college', name: '大学生专属Skill', count: 4 },
  { key: 'utility', name: '通用工具Skill', count: 4 },
]

function categoryTagType(cat: string) {
  const map: Record<string, string> = { basic: '', college: 'success', utility: 'warning' }
  return map[cat] || 'info'
}

function categoryLabel(cat: string) {
  const map: Record<string, string> = { basic: '基础', college: '大学生', utility: '工具' }
  return map[cat] || cat
}

onMounted(async () => {
  try {
    const res = await get<{ skills: SkillMeta[] }>('/skills')
    skills.value = res.data.skills
  } catch (e) {
    // 使用默认数据
    skills.value = [
      // 基础Skill
      { name: 'resume_parse', display_name: '简历解析', description: '智能解析简历文件，提取结构化信息', version: '1.0.0', category: 'basic', status: 'active', tags: ['简历', '解析', 'NLP'] },
      { name: 'job_match', display_name: '人岗匹配', description: '多维度智能人岗匹配算法', version: '1.0.0', category: 'basic', status: 'active', tags: ['匹配', 'AI评分'] },
      { name: 'interview_question', display_name: '面试题生成', description: '根据岗位JD智能生成面试题目', version: '1.0.0', category: 'basic', status: 'active', tags: ['面试', 'AI生成'] },
      { name: 'evaluation_report', display_name: '评估报告', description: '综合求职竞争力评估报告', version: '1.0.0', category: 'basic', status: 'active', tags: ['报告', '可视化'] },
      { name: 'communication_email', display_name: '沟通邮件', description: '智能生成求职相关邮件', version: '1.0.0', category: 'basic', status: 'active', tags: ['邮件', '模板'] },
      // 大学生专属Skill
      { name: 'resume_optimize', display_name: '简历优化', description: 'AI驱动简历优化：润色+STAR法则+评分', version: '2.0.0', category: 'college', status: 'active', tags: ['简历', '优化', '大学生'] },
      { name: 'interview_mock', display_name: '面试模拟', description: '真实面试场景模拟，AI即时反馈评分', version: '2.0.0', category: 'college', status: 'active', tags: ['面试', '模拟', '练习'] },
      { name: 'offer_compare', display_name: 'Offer对比', description: '多维度Offer分析决策', version: '2.0.0', category: 'college', status: 'active', tags: ['Offer', '决策'] },
      { name: 'career_plan', display_name: '求职规划', description: '个性化职业发展路径规划', version: '2.0.0', category: 'college', status: 'active', tags: ['规划', '职业'] },
      // 通用工具Skill
      { name: 'web_search', display_name: '网页搜索', description: '实时搜索招聘信息、公司资讯', version: '1.0.0', category: 'utility', status: 'active', tags: ['搜索', '实时'] },
      { name: 'file_processor', display_name: '文件处理', description: '简历文件解析与格式转换', version: '1.0.0', category: 'utility', status: 'active', tags: ['文件', '解析'] },
      { name: 'email_sender', display_name: '邮件发送', description: '求职邮件发送与管理', version: '1.0.0', category: 'utility', status: 'active', tags: ['邮件', '发送'] },
      { name: 'data_visualizer', display_name: '数据可视化', description: '求职数据图表展示', version: '1.0.0', category: 'utility', status: 'active', tags: ['可视化', '图表'] },
    ]
  }
})
</script>

<style scoped>
.skill-card {
  height: 100%;
}
.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.skill-name {
  font-weight: bold;
}
.skill-desc {
  color: #666;
  font-size: 13px;
  min-height: 40px;
}
.skill-tags {
  margin: 8px 0;
}
.skill-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}
.skill-status.active {
  color: #67c23a;
}
</style>
