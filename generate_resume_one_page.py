#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简历生成脚本 - AI Agent 工程师（一页版）
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

def add_heading_custom(doc, text, level=1):
    """添加自定义标题"""
    heading = doc.add_heading(text, level=level)
    heading_format = heading.paragraph_format
    heading_format.space_before = Pt(6)
    heading_format.space_after = Pt(3)

    # 设置标题字体
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run.font.size = Pt(12) if level == 1 else Pt(11)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 51, 102)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    return heading

def add_paragraph_custom(doc, text, bold=False, indent=False, font_size=9):
    """添加自定义段落"""
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = '宋体'
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    if indent:
        para.paragraph_format.left_indent = Inches(0.2)

    para.paragraph_format.space_after = Pt(1)
    para.paragraph_format.line_spacing = 1.0

    return para

def create_resume():
    """创建简历文档"""
    doc = Document()

    # 设置页面边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)

    # ==================== 个人信息 ====================
    title = doc.add_heading('【姓名】', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(2)
    for run in title.runs:
        run.font.name = '微软雅黑'
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 51, 102)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    # 联系方式
    contact = doc.add_paragraph()
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact.paragraph_format.space_after = Pt(4)
    contact_text = '手机：【手机号】 | 邮箱：【邮箱地址】 | GitHub：【GitHub链接】'
    run = contact.add_run(contact_text)
    run.font.name = '宋体'
    run.font.size = Pt(9)
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    # ==================== 求职意向 ====================
    add_heading_custom(doc, '求职意向', level=1)
    add_paragraph_custom(doc, 'AI Agent 工程师 / LLM 应用工程师', bold=True, font_size=9)

    # ==================== 教育背景 ====================
    add_heading_custom(doc, '教育背景', level=1)
    add_paragraph_custom(doc, '【学校名称】 | 【专业名称】 | 【学历】 | 【毕业时间】', bold=True, font_size=9)

    # ==================== 专业技能 ====================
    add_heading_custom(doc, '专业技能', level=1)
    add_paragraph_custom(doc, '• AI Agent：LangChain、LangGraph（State/Nodes/Edges/Checkpoint）、MCP 协议、多 Agent 架构（Supervisor 模式）', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 工程化：分层架构设计、上下文工程、记忆机制、安全机制（工具层隔离、SQL 注入防护）、配置管理', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 数据库：PostgreSQL、SQLAlchemy ORM、pgvector 向量数据库、Checkpoint 持久化、Alembic 迁移', indent=True, font_size=9)
    add_paragraph_custom(doc, '• RAG：文档 chunk 切分、embedding 生成、向量检索、相似度搜索、上下文裁剪', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 计算机视觉：DEIM v2 小目标检测、OC-SORT 目标跟踪、嵌入式开发（ESP32）、边缘计算优化', indent=True, font_size=9)

    # ==================== 项目经验 ====================
    add_heading_custom(doc, '项目经验', level=1)

    # 项目 1
    add_paragraph_custom(doc, '田间作物病虫害防治 AI Agent 系统', bold=True, font_size=9)
    add_paragraph_custom(doc, '基于 LangGraph 的智能农业病虫害防治系统，采用 Supervisor 模式多 Agent 架构（病虫害识别/防治方案/用药指导 Agent），实现病虫害识别、防治方案推荐、用药指导等功能。', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 技术栈：LangGraph + DEIM v2 小目标检测 + PostgreSQL + pgvector + RAG', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 核心功能：基于 DEIM v2 算法的病虫害图像识别、根据作物类型和生长阶段推荐防治方案、农药使用指导、长期记忆管理', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 技术亮点：完整分层架构（API→Agent→工具→服务→数据库）、严格安全机制（工具层与数据库隔离）、上下文工程优化（动态裁剪保持 Tool Calls 完整性）、LLM 结构化提取长期记忆、多模态融合（CV + LLM）', indent=True, font_size=9)

    # 项目 2
    add_paragraph_custom(doc, '田间虫害跟踪计数系统', bold=True, font_size=9)
    add_paragraph_custom(doc, '基于计算机视觉和嵌入式系统的虫害自动监测与计数系统，实现实时虫害检测、跟踪计数、数据采集等功能。', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 技术栈：OC-SORT 目标跟踪 + 贝叶斯统计 + ESP32 微控制器 + 边缘计算', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 核心功能：实时虫害图像采集、OC-SORT 算法跟踪虫害轨迹避免重复计数、多目标同时跟踪、环境数据关联分析', indent=True, font_size=9)
    add_paragraph_custom(doc, '• 技术亮点：ESP32 边缘计算降低云端压力、OC-SORT 算法适配嵌入式平台、贝叶斯统计提高预测准确度、低功耗设计支持长时间野外部署', indent=True, font_size=9)

    # ==================== 自我评价 ====================
    add_heading_custom(doc, '自我评价', level=1)
    add_paragraph_custom(doc, '系统学习 AI Agent 开发完整技术栈，从基础概念到工程化实践，具备独立开发 AI Agent 系统能力。深入理解 LangGraph 核心机制和多 Agent 架构设计，注重系统安全性和工程化规范。具备计算机视觉和嵌入式开发跨领域能力，对 AI Agent 技术充满热情，期待在该领域深入发展。', indent=True, font_size=9)

    # 保存文档
    output_path = '/mnt/d/Will/AI_Tools/ai-agent-interview-guide/project-python/AI_Agent工程师简历_一页版.docx'
    doc.save(output_path)
    print(f'✅ 简历已生成：{output_path}')
    return output_path

if __name__ == '__main__':
    create_resume()
