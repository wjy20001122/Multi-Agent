#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简历生成脚本 - AI Agent 工程师
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()

    # 创建边框元素
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = parse_xml(r'<w:tcBorders %s/>' % nsdecls('w'))
        tcPr.append(tcBorders)

    for edge in ('top', 'left', 'bottom', 'right'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = parse_xml(r'<w:{} {}/>'.format(edge, nsdecls('w')))
                tcBorders.append(element)

            for key in ["sz", "val", "color", "space", "shadow"]:
                if key in edge_data:
                    element.set(qn('w:{}'.format(key)), str(edge_data[key]))

def add_heading_custom(doc, text, level=1):
    """添加自定义标题"""
    heading = doc.add_heading(text, level=level)
    heading_format = heading.paragraph_format
    heading_format.space_before = Pt(12)
    heading_format.space_after = Pt(6)

    # 设置标题字体
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run.font.size = Pt(14) if level == 1 else Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 51, 102)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    return heading

def add_paragraph_custom(doc, text, bold=False, indent=False):
    """添加自定义段落"""
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = '宋体'
    run.font.size = Pt(10.5)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    if indent:
        para.paragraph_format.left_indent = Inches(0.3)

    para.paragraph_format.space_after = Pt(3)
    para.paragraph_format.line_spacing = 1.15

    return para

def create_resume():
    """创建简历文档"""
    doc = Document()

    # 设置页面边距
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # ==================== 个人信息 ====================
    title = doc.add_heading('【姓名】', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = '微软雅黑'
        run.font.size = Pt(18)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 51, 102)
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    # 联系方式
    contact = doc.add_paragraph()
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_text = '手机：【手机号】 | 邮箱：【邮箱地址】 | GitHub：【GitHub链接】'
    run = contact.add_run(contact_text)
    run.font.name = '宋体'
    run.font.size = Pt(10)
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    doc.add_paragraph()  # 空行

    # ==================== 求职意向 ====================
    add_heading_custom(doc, '求职意向', level=1)
    add_paragraph_custom(doc, '期望岗位：AI Agent 工程师 / LLM 应用工程师', bold=True)

    # ==================== 教育背景 ====================
    add_heading_custom(doc, '教育背景', level=1)
    add_paragraph_custom(doc, '【学校名称】 | 【专业名称】 | 【学历】 | 【毕业时间】', bold=True)
    add_paragraph_custom(doc, '• 主修课程：【相关课程，如：数据结构、算法、机器学习、深度学习等】', indent=True)

    # ==================== 专业技能 ====================
    add_heading_custom(doc, '专业技能', level=1)

    skills = [
        ('AI Agent 开发框架', [
            'LangChain：掌握核心组件（LLM、Prompt、Chain、Memory）及应用开发',
            'LangGraph：精通 State 管理、Nodes & Edges、Conditional Edge & Loop、Checkpoint 机制',
            'MCP（Model Context Protocol）：理解 Client-Server 架构，掌握 Tools/Resources/Prompts 三种能力模块'
        ]),
        ('AI Agent 工程化能力', [
            '分层架构设计：API 接入层 → Agent 编排层 → 工具层 → 服务层 → 数据库层',
            '安全机制：工具层与数据库隔离、身份信息从系统上下文提取、SQL 注入防护',
            '上下文工程：System Prompt 构建、长期记忆管理、会话摘要、RAG 资料整合、Token 预算控制',
            '记忆机制：长期记忆结构化提取、Policy 层过滤、记忆持久化与检索',
            '多 Agent 架构：Supervisor 模式、Agent 间协作、统一工具节点、路由决策'
        ]),
        ('数据库与持久化', [
            'PostgreSQL：数据库设计（users/conversations/messages/memories 表）、连接池配置',
            'SQLAlchemy ORM：参数化查询、数据迁移（Alembic）',
            'pgvector：向量数据库、文档 embedding 存储与检索',
            'LangGraph Checkpoint：PostgresSaver 实现三层持久化（checkpoint + messages + memories）'
        ]),
        ('RAG 与检索增强', [
            '文档处理：chunk 切分、embedding 生成、向量存储',
            '检索策略：相似度搜索、混合检索、重排序',
            '上下文裁剪：按相关性和 Token 预算动态调整'
        ]),
        ('编程语言与工具', [
            'Python：熟练掌握，用于 AI Agent 开发、数据处理、API 开发',
            '计算机视觉：DEIM v2 小目标检测、OC-SORT 目标跟踪算法',
            '嵌入式开发：ESP32 微控制器编程、边缘计算优化',
            '配置管理：config.py + .env、日志系统、异常处理、权限校验',
            'Git：版本控制、协作开发'
        ])
    ]

    for skill_category, skill_items in skills:
        add_paragraph_custom(doc, f'【{skill_category}】', bold=True)
        for item in skill_items:
            add_paragraph_custom(doc, f'• {item}', indent=True)

    # ==================== 项目经验 ====================
    add_heading_custom(doc, '项目经验', level=1)

    # 项目 1
    add_paragraph_custom(doc, '田间作物病虫害防治 AI Agent 系统', bold=True)
    add_paragraph_custom(doc, '项目描述：', bold=True, indent=True)
    add_paragraph_custom(doc, '基于 LangGraph 构建的智能农业病虫害防治系统，通过多 Agent 协作实现病虫害识别、防治方案推荐、用药指导等功能。', indent=True)

    add_paragraph_custom(doc, '技术架构：', bold=True, indent=True)
    add_paragraph_custom(doc, '• 采用 Supervisor 模式的多 Agent 架构，包含病虫害识别 Agent、防治方案 Agent、用药指导 Agent', indent=True)
    add_paragraph_custom(doc, '• 实现完整的分层架构：API 层、Agent 编排层、工具层、服务层、数据库层', indent=True)
    add_paragraph_custom(doc, '• 小目标检测：DEIM v2（Deformable DETR with Improved Matching）算法实现田间病虫害精准识别', indent=True)
    add_paragraph_custom(doc, '• 使用 PostgreSQL + pgvector 存储病虫害知识库，支持向量检索', indent=True)
    add_paragraph_custom(doc, '• 集成 RAG 技术，从农业知识库中检索相关防治方案', indent=True)

    add_paragraph_custom(doc, '核心功能：', bold=True, indent=True)
    add_paragraph_custom(doc, '• 病虫害识别：基于 DEIM v2 小目标检测算法识别田间作物病虫害，支持图像和文字描述输入', indent=True)
    add_paragraph_custom(doc, '• 防治方案推荐：根据病虫害类型、作物种类、生长阶段推荐防治方案', indent=True)
    add_paragraph_custom(doc, '• 用药指导：提供农药使用剂量、施用方法、安全间隔期等信息', indent=True)
    add_paragraph_custom(doc, '• 长期记忆：记录用户田间情况、历史防治记录，提供个性化建议', indent=True)

    add_paragraph_custom(doc, '技术亮点：', bold=True, indent=True)
    add_paragraph_custom(doc, '• DEIM v2 小目标检测：针对田间复杂环境优化，提升小尺寸病虫害检测精度', indent=True)
    add_paragraph_custom(doc, '• 实现了严格的安全机制，工具层不直接访问数据库，所有操作通过服务层', indent=True)
    add_paragraph_custom(doc, '• 上下文工程优化：动态裁剪历史对话，保持 Tool Calls 完整性，避免断链', indent=True)
    add_paragraph_custom(doc, '• 记忆机制：通过 LLM 结构化提取长期记忆，Policy 层过滤敏感信息', indent=True)
    add_paragraph_custom(doc, '• 多模态融合：结合计算机视觉（DEIM v2）和 LLM 推理能力，提供智能化防治建议', indent=True)

    doc.add_paragraph()  # 空行

    # 项目 2
    add_paragraph_custom(doc, '田间虫害跟踪计数系统', bold=True)
    add_paragraph_custom(doc, '项目描述：', bold=True, indent=True)
    add_paragraph_custom(doc, '基于计算机视觉和嵌入式系统的虫害自动监测与计数系统，实现实时虫害检测、跟踪计数、数据采集等功能。', indent=True)

    add_paragraph_custom(doc, '技术架构：', bold=True, indent=True)
    add_paragraph_custom(doc, '• 目标跟踪：OC-SORT（Observation-Centric SORT）算法实现虫害目标跟踪与计数', indent=True)
    add_paragraph_custom(doc, '• 统计分析：贝叶斯方法进行虫害数量统计和趋势预测', indent=True)
    add_paragraph_custom(doc, '• 硬件平台：ESP32 微控制器实现边缘计算和数据采集', indent=True)
    add_paragraph_custom(doc, '• 系统集成：摄像头采集 + 图像处理 + 数据传输完整链路', indent=True)

    add_paragraph_custom(doc, '核心功能：', bold=True, indent=True)
    add_paragraph_custom(doc, '• 实时检测：通过摄像头实时捕获田间虫害图像', indent=True)
    add_paragraph_custom(doc, '• 目标跟踪：使用 OC-SORT 算法跟踪虫害移动轨迹，避免重复计数', indent=True)
    add_paragraph_custom(doc, '• 智能计数：准确统计虫害数量，支持多目标同时跟踪', indent=True)
    add_paragraph_custom(doc, '• 数据采集：ESP32 采集环境数据（温度、湿度等）与虫害数据关联分析', indent=True)

    add_paragraph_custom(doc, '技术亮点：', bold=True, indent=True)
    add_paragraph_custom(doc, '• 边缘计算：在 ESP32 上实现轻量级图像处理，降低云端计算压力', indent=True)
    add_paragraph_custom(doc, '• 算法优化：OC-SORT 算法适配嵌入式平台，保证实时性和准确性', indent=True)
    add_paragraph_custom(doc, '• 贝叶斯统计：结合历史数据和环境因素，提高虫害数量预测准确度', indent=True)
    add_paragraph_custom(doc, '• 低功耗设计：优化系统功耗，支持长时间野外部署', indent=True)

    # ==================== 自我评价 ====================
    add_heading_custom(doc, '自我评价', level=1)
    add_paragraph_custom(doc, '• 系统学习了 AI Agent 开发的完整技术栈，从基础概念到工程化实践，具备独立开发 AI Agent 系统的能力')
    add_paragraph_custom(doc, '• 深入理解 LangGraph 核心机制和多 Agent 架构设计，能够根据业务需求设计合理的 Agent 协作方案')
    add_paragraph_custom(doc, '• 注重系统安全性和工程化规范，熟悉分层架构、依赖管理、配置管理等最佳实践')
    add_paragraph_custom(doc, '• 具备良好的学习能力和问题解决能力，能够快速掌握新技术并应用到实际项目中')
    add_paragraph_custom(doc, '• 对 AI Agent 技术充满热情，持续关注行业动态，期待在 AI Agent 领域深入发展')

    # 保存文档
    output_path = '/mnt/d/Will/AI_Tools/ai-agent-interview-guide/project-python/AI_Agent工程师简历.docx'
    doc.save(output_path)
    print(f'✅ 简历已生成：{output_path}')
    return output_path

if __name__ == '__main__':
    create_resume()
