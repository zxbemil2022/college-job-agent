"""
简历解析器 —— 从 PDF/DOCX/TXT 文件中提取文本

支持：PDF(需要PyPDF2)、DOCX(需要python-docx)、TXT
"""
import os
import re


class ResumeParser:
    """简历文件解析器"""

    def extract_text(self, file_path: str, file_type: str) -> str:
        """根据文件类型提取文本"""
        if not os.path.exists(file_path):
            return ""

        try:
            if file_type == "pdf":
                return self._extract_pdf(file_path)
            elif file_type in ("docx", "doc"):
                return self._extract_docx(file_path)
            elif file_type == "txt":
                return self._extract_txt(file_path)
            else:
                return f"[不支持的文件格式: {file_type}]"
        except Exception as e:
            return f"[文本提取失败: {str(e)}]\n\n文件已保存: {file_path}"

    def _extract_pdf(self, file_path: str) -> str:
        """从PDF提取文本"""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(file_path)
            texts = []
            for page in reader.pages[:10]:  # 最多10页
                text = page.extract_text()
                if text:
                    texts.append(text)
            return "\n\n".join(texts)
        except ImportError:
            return self._fallback_info(file_path, "PDF", "pip install PyPDF2")
        except Exception as e:
            return self._fallback_info(file_path, "PDF", str(e))

    def _extract_docx(self, file_path: str) -> str:
        """从DOCX提取文本"""
        try:
            from docx import Document
            doc = Document(file_path)
            texts = []
            for para in doc.paragraphs[:200]:  # 最多200段
                if para.text.strip():
                    texts.append(para.text)
            return "\n".join(texts)
        except ImportError:
            return self._fallback_info(file_path, "DOCX", "pip install python-docx")
        except Exception as e:
            return self._fallback_info(file_path, "DOCX", str(e))

    def _extract_txt(self, file_path: str) -> str:
        """从TXT提取文本"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="gbk") as f:
                return f.read()

    def _fallback_info(self, file_path: str, file_type: str, reason: str) -> str:
        """解析失败时的提示信息"""
        file_size = os.path.getsize(file_path)
        return (
            f"[{file_type}文本提取需要安装依赖]\n"
            f"文件: {os.path.basename(file_path)}\n"
            f"大小: {file_size} bytes\n"
            f"原因: {reason}\n\n"
            f"安装方法:\n"
            f"  pip install PyPDF2    # PDF解析\n"
            f"  pip install python-docx  # Word解析\n\n"
            f"安装后重新上传即可自动解析。\n"
            f"当前您也可以直接粘贴简历文本到对话框中，AI助手将为您解析。"
        )

    def extract_keywords(self, text: str) -> dict:
        """从文本中提取关键词信息（正则规则引擎）"""
        info = {}

        # 邮箱
        email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        if email_match:
            info["email"] = email_match.group()

        # 手机号
        phone_match = re.search(r'1[3-9]\d{9}', text)
        if phone_match:
            info["phone"] = phone_match.group()

        # 学校和专业关键词
        universities = ["北京大学", "清华大学", "浙江大学", "上海交大", "复旦大学",
                       "南京大学", "武汉大学", "华中科技", "中山大学", "哈工大",
                       "西安交大", "中国科大", "同济大学", "北京航空航天"]
        for uni in universities:
            if uni in text:
                info["university"] = uni
                break

        # 技能关键词
        skills_keywords = [
            "Python", "Java", "JavaScript", "TypeScript", "C++", "Go", "Rust",
            "React", "Vue", "Angular", "Node.js", "Spring", "Django", "Flask",
            "MySQL", "Redis", "MongoDB", "PostgreSQL", "Docker", "Kubernetes",
            "Git", "Linux", "AWS", "机器学习", "深度学习", "NLP", "数据分析",
        ]
        found_skills = [s for s in skills_keywords if s.lower() in text.lower()]
        if found_skills:
            info["skills"] = found_skills

        return info
