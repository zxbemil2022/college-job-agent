-- ============================================================
-- CollegeJobAgent 数据库初始化脚本
-- 数据库: college_job_agent
-- 6张核心表 + 索引
-- ============================================================

CREATE DATABASE IF NOT EXISTS `college_job_agent`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE `college_job_agent`;

-- ============================================================
-- 1. 用户表 (users)
-- ============================================================
CREATE TABLE IF NOT EXISTS `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `email` VARCHAR(100) NOT NULL COMMENT '邮箱',
  `hashed_password` VARCHAR(255) NOT NULL COMMENT '加密密码',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号',
  `full_name` VARCHAR(50) DEFAULT NULL COMMENT '真实姓名',
  `university` VARCHAR(100) DEFAULT NULL COMMENT '学校',
  `major` VARCHAR(100) DEFAULT NULL COMMENT '专业',
  `graduation_year` INT DEFAULT NULL COMMENT '毕业年份',
  `role` ENUM('student', 'admin') DEFAULT 'student' COMMENT '角色',
  `avatar_url` VARCHAR(500) DEFAULT NULL COMMENT '头像URL',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否激活',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  UNIQUE INDEX `idx_username` (`username`),
  UNIQUE INDEX `idx_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ============================================================
-- 2. 简历表 (resumes)
-- ============================================================
CREATE TABLE IF NOT EXISTS `resumes` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL COMMENT '用户ID',
  `title` VARCHAR(100) NOT NULL COMMENT '简历标题',
  `status` ENUM('draft', 'active', 'archived') DEFAULT 'draft' COMMENT '简历状态',
  `full_name` VARCHAR(50) DEFAULT NULL COMMENT '姓名',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '电话',
  `university` VARCHAR(100) DEFAULT NULL COMMENT '学校',
  `major` VARCHAR(100) DEFAULT NULL COMMENT '专业',
  `degree` VARCHAR(50) DEFAULT NULL COMMENT '学历',
  `graduation_year` INT DEFAULT NULL COMMENT '毕业年份',
  `gpa` FLOAT DEFAULT NULL COMMENT 'GPA',
  `skills` JSON DEFAULT NULL COMMENT '技能列表',
  `education` JSON DEFAULT NULL COMMENT '教育经历',
  `internships` JSON DEFAULT NULL COMMENT '实习经历',
  `projects` JSON DEFAULT NULL COMMENT '项目经历',
  `awards` JSON DEFAULT NULL COMMENT '获奖经历',
  `certifications` JSON DEFAULT NULL COMMENT '证书列表',
  `languages` JSON DEFAULT NULL COMMENT '语言能力',
  `raw_text` TEXT DEFAULT NULL COMMENT '简历原始文本',
  `embedding_vector` JSON DEFAULT NULL COMMENT '文本向量',
  `parsed_data` JSON DEFAULT NULL COMMENT '解析后的结构化数据',
  `file_url` VARCHAR(500) DEFAULT NULL COMMENT '简历文件URL',
  `file_type` VARCHAR(20) DEFAULT NULL COMMENT '文件类型',
  `ai_score` FLOAT DEFAULT NULL COMMENT 'AI综合评分',
  `ai_suggestions` JSON DEFAULT NULL COMMENT 'AI优化建议',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_user_id` (`user_id`),
  CONSTRAINT `fk_resumes_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='简历表';

-- ============================================================
-- 3. 岗位表 (jobs)
-- ============================================================
CREATE TABLE IF NOT EXISTS `jobs` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(200) NOT NULL COMMENT '岗位名称',
  `company` VARCHAR(200) NOT NULL COMMENT '公司名称',
  `company_logo` VARCHAR(500) DEFAULT NULL COMMENT '公司Logo URL',
  `company_size` VARCHAR(50) DEFAULT NULL COMMENT '公司规模',
  `company_industry` VARCHAR(100) DEFAULT NULL COMMENT '公司行业',
  `job_type` ENUM('full_time', 'internship', 'part_time', 'campus') DEFAULT 'full_time' COMMENT '工作类型',
  `status` ENUM('open', 'closed', 'expired') DEFAULT 'open' COMMENT '岗位状态',
  `department` VARCHAR(100) DEFAULT NULL COMMENT '部门',
  `location` VARCHAR(100) DEFAULT NULL COMMENT '工作地点',
  `salary_min` INT DEFAULT NULL COMMENT '薪资下限',
  `salary_max` INT DEFAULT NULL COMMENT '薪资上限',
  `salary_unit` VARCHAR(10) DEFAULT '月' COMMENT '薪资单位',
  `experience_required` VARCHAR(50) DEFAULT NULL COMMENT '经验要求',
  `education_required` VARCHAR(50) DEFAULT NULL COMMENT '学历要求',
  `headcount` INT DEFAULT 1 COMMENT '招聘人数',
  `description` TEXT DEFAULT NULL COMMENT '职位描述',
  `requirements` JSON DEFAULT NULL COMMENT '任职要求',
  `responsibilities` JSON DEFAULT NULL COMMENT '岗位职责',
  `benefits` JSON DEFAULT NULL COMMENT '福利待遇',
  `tags` JSON DEFAULT NULL COMMENT '标签',
  `embedding_vector` JSON DEFAULT NULL COMMENT '岗位描述向量',
  `source` VARCHAR(50) DEFAULT NULL COMMENT '数据来源',
  `source_url` VARCHAR(500) DEFAULT NULL COMMENT '原始链接',
  `posted_date` DATETIME DEFAULT NULL COMMENT '发布日期',
  `deadline` DATETIME DEFAULT NULL COMMENT '截止日期',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_title` (`title`),
  INDEX `idx_company` (`company`),
  INDEX `idx_location` (`location`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='岗位表';

-- ============================================================
-- 4. 面试表 (interviews)
-- ============================================================
CREATE TABLE IF NOT EXISTS `interviews` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL COMMENT '用户ID',
  `application_id` INT DEFAULT NULL COMMENT '关联投递ID',
  `job_id` INT DEFAULT NULL COMMENT '关联岗位ID',
  `title` VARCHAR(200) NOT NULL COMMENT '面试标题',
  `interview_type` ENUM('technical', 'hr', 'group', 'case', 'ai_mock') DEFAULT 'ai_mock' COMMENT '面试类型',
  `status` ENUM('scheduled', 'in_progress', 'completed', 'cancelled') DEFAULT 'scheduled' COMMENT '面试状态',
  `questions` JSON DEFAULT NULL COMMENT '面试题目列表',
  `answers` JSON DEFAULT NULL COMMENT '回答记录',
  `feedback` JSON DEFAULT NULL COMMENT 'AI反馈',
  `ai_score` FLOAT DEFAULT NULL COMMENT 'AI综合评分',
  `ai_summary` TEXT DEFAULT NULL COMMENT 'AI总结评价',
  `strengths` JSON DEFAULT NULL COMMENT '优势亮点',
  `weaknesses` JSON DEFAULT NULL COMMENT '待改进点',
  `tips` JSON DEFAULT NULL COMMENT '改进建议',
  `scheduled_time` DATETIME DEFAULT NULL COMMENT '预定面试时间',
  `duration_minutes` INT DEFAULT 30 COMMENT '面试时长(分钟)',
  `completed_at` DATETIME DEFAULT NULL COMMENT '完成时间',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_user_id` (`user_id`),
  CONSTRAINT `fk_interviews_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_interviews_app` FOREIGN KEY (`application_id`) REFERENCES `applications`(`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_interviews_job` FOREIGN KEY (`job_id`) REFERENCES `jobs`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='面试表';

-- ============================================================
-- 5. 投递记录表 (applications)
-- ============================================================
CREATE TABLE IF NOT EXISTS `applications` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL COMMENT '用户ID',
  `resume_id` INT DEFAULT NULL COMMENT '使用的简历ID',
  `job_id` INT DEFAULT NULL COMMENT '岗位ID',
  `status` ENUM('draft','submitted','screening','written_test','interview','offer','rejected','withdrawn') DEFAULT 'draft' COMMENT '投递状态',
  `cover_letter` TEXT DEFAULT NULL COMMENT '求职信',
  `match_score` FLOAT DEFAULT NULL COMMENT '人岗匹配度',
  `match_detail` JSON DEFAULT NULL COMMENT '匹配详情',
  `timeline` JSON DEFAULT NULL COMMENT '状态变更时间线',
  `submitted_at` DATETIME DEFAULT NULL COMMENT '投递时间',
  `offer_detail` JSON DEFAULT NULL COMMENT 'Offer详情',
  `notes` TEXT DEFAULT NULL COMMENT '备注',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_job_id` (`job_id`),
  CONSTRAINT `fk_applications_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_applications_resume` FOREIGN KEY (`resume_id`) REFERENCES `resumes`(`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_applications_job` FOREIGN KEY (`job_id`) REFERENCES `jobs`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='投递记录表';

-- ============================================================
-- 6. 对话记录表 (conversations)
-- ============================================================
CREATE TABLE IF NOT EXISTS `conversations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL COMMENT '用户ID',
  `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
  `role` VARCHAR(20) NOT NULL COMMENT '角色: user/assistant/system',
  `content` TEXT NOT NULL COMMENT '消息内容',
  `message_type` VARCHAR(20) DEFAULT 'text' COMMENT '消息类型',
  `intent` VARCHAR(50) DEFAULT NULL COMMENT '识别到的意图',
  `agent_name` VARCHAR(50) DEFAULT NULL COMMENT '处理的Agent名称',
  `skill_used` VARCHAR(100) DEFAULT NULL COMMENT '使用的Skill名称',
  `metadata` JSON DEFAULT NULL COMMENT '额外元数据',
  `tokens_used` INT DEFAULT NULL COMMENT '消耗Token数',
  `response_time_ms` INT DEFAULT NULL COMMENT '响应时间(毫秒)',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_session_id` (`session_id`),
  CONSTRAINT `fk_conversations_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='对话记录表';

-- ============================================================
-- 调整外键顺序（interviews表依赖applications表需先创建）
-- 若执行报错请按顺序：users → resumes → jobs → applications → interviews → conversations
-- ============================================================
