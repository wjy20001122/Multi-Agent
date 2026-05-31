# -*- coding: utf-8 -*-
"""对话 API：非流式与流式输出。"""

from __future__ import annotations

import json
import uuid
from typing import AsyncIterator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from loguru import logger
from openai import AsyncOpenAI

from app.config import get_settings
from app.core.intent.recognizer import IntentRecognizer
from app.infrastructure.llm.model_router import ModelConfig, ModelRouter
from app.infrastructure.trace.tracer import Tracer
from app.models.schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])
### 内部私变量：链路追踪器、意图识别器实例
### 用于在路由函数中直接访问
_tracer = Tracer()
_intent = IntentRecognizer()


def _build_router() -> ModelRouter:
    """根据配置构造模型路由器。"""
    settings = get_settings()
    if not settings.openai_api_key:
        raise HTTPException(status_code=503, detail="未配置 OPENAI_API_KEY，无法调用模型")
    cfg = ModelConfig(
        model_id=settings.openai_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_api_base or None,
        priority=0,
        weight=1.0,
    )
    return ModelRouter([cfg])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """非流式对话：经意图识别与链路追踪后返回完整回复。"""
    ### 生成唯一跟踪 ID
    ### 用于在链路追踪中关联所有相关事件
    trace_id = str(uuid.uuid4())
    span = _tracer.start_trace(trace_id, "chat")

    try:
        # 提取用户最新输入文本，若消息列表为空则使用空字符串
        user_text = request.messages[-1].content if request.messages else ""
        # 调用意图识别器分析用户输入的意图
        intent = await _intent.recognize(user_text)
        # 根据识别结果生成澄清提示，用于低置信度场景
        clarify = await _intent.clarify(user_text, intent)
        logger.info(
            "意图 intent={} conf={} sub={}",
            intent.intent,
            intent.confidence,
            intent.sub_intent,  # 子意图，用于更细粒度的意图分类
        )

        router_llm = _build_router()
        messages = [m.model_dump() for m in request.messages]
        # 当意图识别置信度低于阈值且存在澄清提示时，添加系统提示以引导模型澄清
        if clarify and intent.confidence < _intent.confidence_threshold:
            messages.append(
                {
                    "role": "system",
                    "content": f"（系统提示：{clarify}）",
                }
            )
        resp = await router_llm.chat(
            messages,
            model_preference=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        # 结束 Span，记录模型调用结果
        _tracer.end_span(
            span,
            result={"model": resp.model_id, "usage": resp.usage},
        )

        return ChatResponse(
            id=str(uuid.uuid4()),
            model=resp.model_id,
            content=resp.content,
            trace_id=trace_id,
            usage=resp.usage,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("chat 失败: {}", exc)
        _tracer.end_span(span, error=str(exc))
        raise HTTPException(status_code=500, detail=f"对话失败: {exc!s}") from exc

### 流式输出生成器
### 用于生成 SSE 格式的流式回复
async def _stream_generator(
    request: ChatRequest,
    trace_id: str,
) -> AsyncIterator[bytes]:
    """SSE 风格流：每行 data: {json}\\n\\n。"""
    settings = get_settings()
    if not settings.openai_api_key:
        yield b"data: " + json.dumps({"error": "未配置 API Key"}, ensure_ascii=False).encode() + b"\n\n"
        return
    # 没有使用模型路由可以优化，当前直接调用 OpenAI 客户端
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_api_base or None,
    )
    messages = [m.model_dump() for m in request.messages]
    model = request.model or settings.openai_model

    try:
        stream = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                payload = {"content": delta, "trace_id": trace_id}
                yield b"data: " + json.dumps(payload, ensure_ascii=False).encode() + b"\n\n"
        yield b"data: " + json.dumps({"done": True}, ensure_ascii=False).encode() + b"\n\n"
    except Exception as exc:
        logger.exception("chat_stream 失败: {}", exc)
        yield b"data: " + json.dumps({"error": str(exc)}, ensure_ascii=False).encode() + b"\n\n"


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """流式输出（Server-Sent Events 兼容格式）。"""
    # 生成唯一追踪ID，用于标识本次流式请求的全链路
    trace_id = str(uuid.uuid4())
    # 启动链路追踪Span，标记流式对话开始
    span = _tracer.start_trace(trace_id, "chat_stream")
    # 结束Span并记录流式模式标识
    _tracer.end_span(span, result={"mode": "stream"})

    return StreamingResponse(
        _stream_generator(request, trace_id),
        media_type="text/event-stream",
        # 设置响应头：禁用缓存、保持连接、携带追踪ID
        headers={
            "Cache-Control": "no-cache",  # 禁止浏览器缓存流式响应
            "Connection": "keep-alive",   # 保持长连接，确保流式传输不中断
            "X-Trace-Id": trace_id,       # 将链路追踪ID暴露给客户端，便于问题排查
        },
    )
