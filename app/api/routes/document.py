# -*- coding: utf-8 -*-
"""文档管理 API：上传与列表。"""

from __future__ import annotations

import asyncio
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.etl import ETLPipeline
from app.infrastructure.database.models import Document, DocumentChunk
from app.infrastructure.database.session import get_async_session
from app.models.schemas import DocumentInfo, DocumentUploadResponse

# 创建 API 路由器实例，用于组织文档相关的路由端点
router = APIRouter(tags=["documents"])


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="上传的文件"),
    session: AsyncSession = Depends(get_async_session),
) -> DocumentUploadResponse:
    """上传文档并执行 ETL 分块后写入数据库。
    
    流程说明：
    1. 创建上传目录（如果不存在）
    2. 生成唯一文档 ID 并保存原始文件到本地
    3. 调用 ETL 管道对文档内容进行解析和分块
    4. 将文档元数据和分块信息写入数据库
    """
    # 定义文件上传的根目录，使用 Path 对象便于跨平台路径处理
    upload_root = Path("uploads")
    # 创建上传目录，parents=True 表示递归创建父目录，exist_ok=True 表示目录已存在时不报错
    upload_root.mkdir(parents=True, exist_ok=True)

    # 生成全局唯一标识符作为文档 ID，确保每个文档有唯一的标识
    doc_id = str(uuid.uuid4())
    # 获取上传文件的原始文件名，如果未提供则使用默认值 "unnamed"
    safe_name = file.filename or "unnamed"
    # 构建目标文件路径，格式为：上传目录/文档ID_原始文件名
    dest = upload_root / f"{doc_id}_{safe_name}"

    try:
        # 异步读取上传文件的二进制内容
        raw = await file.read()
        # 使用 asyncio.to_thread 将同步的文件写入操作放到线程池中执行，避免阻塞事件循环
        await asyncio.to_thread(dest.write_bytes, raw)
    except Exception as exc:
        # 使用 logger.exception 记录异常堆栈信息，便于调试
        logger.exception("保存上传文件失败: {}", exc)
        # 抛出 HTTP 500 错误，表示服务器内部错误
        raise HTTPException(status_code=500, detail=f"保存文件失败: {exc!s}") from exc

    # 实例化 ETL 管道，用于文档解析和分块处理
    pipeline = ETLPipeline()
    try:
        # 调用 ETL 管道的 run_bytes 方法，传入文件内容和元信息，返回解析结果
        etl = await pipeline.run_bytes(
            raw,
            filename=safe_name,
            mime_type=file.content_type,
        )
    except Exception as exc:
        # ETL 处理失败时记录异常，返回 422 错误表示请求内容无法处理
        logger.exception("ETL 失败: {}", exc)
        raise HTTPException(status_code=422, detail=f"文档解析失败: {exc!s}") from exc

    # 创建文档数据库模型实例，包含文档的基本元信息
    doc = Document(
        id=doc_id,                          # 文档唯一标识
        filename=safe_name,                 # 原始文件名
        mime_type=file.content_type,        # 文件的 MIME 类型
        storage_path=str(dest),             # 文件在服务器上的存储路径
        status="ready",                     # 文档处理状态
        meta={"chunk_count": len(etl.chunks)},  # 附加元信息：分块数量
    )
    # 将文档对象添加到数据库会话，等待后续提交
    session.add(doc)

    # 遍历 ETL 处理后的所有文本块，为每个块创建数据库记录
    for i, chunk_text in enumerate(etl.chunks):
        # 创建文档分块的数据库模型实例
        chunk = DocumentChunk(
            id=str(uuid.uuid4()),           # 分块的唯一标识
            document_id=doc_id,             # 关联的文档 ID，建立外键关系
            chunk_index=i,                  # 分块在文档中的顺序索引
            content=chunk_text[:65000],     # 分块内容，限制最大长度为 65000 字符
            vector_id=None,                 # 向量 ID，预留字段用于后续向量检索
            meta=None,                      # 附加元信息，当前为空
        )
        # 将分块对象添加到数据库会话
        session.add(chunk)

    # 提交数据库事务，将所有添加的文档和分块信息持久化到数据库
    await session.commit()

    # 构建并返回上传成功的响应对象
    return DocumentUploadResponse(
        document_id=doc_id,
        filename=safe_name,
        status="ready",
        chunk_count=len(etl.chunks),
        message="上传并分块成功",
    )


@router.get("/documents", response_model=list[DocumentInfo])
async def list_documents(
    session: AsyncSession = Depends(get_async_session),
) -> list[DocumentInfo]:
    """列出已入库文档元数据。
    
    查询说明：
    1. 从数据库中获取所有文档记录
    2. 按创建时间降序排列（最新的在前）
    3. 将数据库模型转换为 API 响应模式
    """
    try:
        # 构建 SQL 查询：选择所有 Document 记录，按 created_at 字段降序排序
        result = await session.execute(select(Document).order_by(Document.created_at.desc()))
        # 获取查询结果中的所有记录，scalars() 用于提取单个列或实体对象
        rows = result.scalars().all()
        # 初始化空列表，用于存储转换后的文档信息
        out: list[DocumentInfo] = []
        # 遍历查询结果，将每个数据库模型转换为 API 响应模式
        for d in rows:
            out.append(
                DocumentInfo(
                    id=d.id,                    # 文档唯一标识
                    filename=d.filename,        # 文档文件名
                    mime_type=d.mime_type,      # 文档 MIME 类型
                    status=d.status,            # 文档处理状态
                    # 将 datetime 对象转换为 ISO 格式字符串，如果存在的话
                    created_at=d.created_at.isoformat() if d.created_at else None,
                )
            )
        # 返回文档信息列表
        return out
    except Exception as exc:
        # 查询过程中发生异常时记录错误日志
        logger.exception("查询文档列表失败: {}", exc)
        # 抛出 HTTP 500 错误，表示服务器内部错误
        raise HTTPException(status_code=500, detail=f"查询失败: {exc!s}") from exc
