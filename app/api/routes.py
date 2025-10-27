"""
FastAPI路由和端点定义
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from app.api.schemas import (
    ChatRequest, ChatResponse, ConversationHistoryResponse, MessageHistory,
    ConversationResetRequest, ConversationResetResponse, HealthCheckResponse,
    ErrorResponse, AgentStatusResponse, SystemMetricsResponse,
    UserProfileRequest, UserProfileResponse, BatchChatRequest, BatchChatResponse,
    ConversationSummaryResponse, FeedbackRequest, FeedbackResponse
)
from app.workflow.graph import CustomerServiceWorkflow
from app.config import settings

logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# 全局工作流实例
workflow = CustomerServiceWorkflow()

# 应用启动时间
app_start_time = datetime.now()

# 简单的内存存储（生产环境应使用Redis或数据库）
conversation_metrics = {}
user_profiles = {}
feedback_storage = {}


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    处理用户聊天消息
    """
    try:
        # 生成对话ID（如果没有提供）
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # 记录请求指标
        background_tasks.add_task(
            _record_conversation_metrics,
            conversation_id,
            request.user_id,
            "chat_request"
        )
        
        # 处理消息
        result = await workflow.process_user_message(
            conversation_id=conversation_id,
            user_id=request.user_id,
            message=request.message,
            user_profile=request.user_profile
        )
        
        if result["success"]:
            return ChatResponse(
                success=True,
                response=result["response"],
                agent_type=result["agent_type"],
                conversation_id=result["conversation_id"],
                metadata=result["metadata"],
                conversation_ended=result.get("conversation_ended", False)
            )
        else:
            logger.error(f"聊天处理失败: {result.get('error')}")
            return ChatResponse(
                success=False,
                response=result.get("response", "系统错误，请稍后再试"),
                agent_type="system",
                conversation_id=conversation_id,
                error=result.get("error")
            )
            
    except Exception as e:
        logger.error(f"聊天端点异常: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"内部服务器错误: {str(e)}"
        )


@router.get("/conversations/{conversation_id}/history", response_model=ConversationHistoryResponse)
async def get_conversation_history(conversation_id: str):
    """
    获取对话历史记录
    """
    try:
        messages = await workflow.get_conversation_history(conversation_id)
        
        message_history = [
            MessageHistory(
                content=msg["content"],
                message_type=msg["message_type"],
                agent_type=msg["agent_type"],
                timestamp=datetime.fromisoformat(msg["timestamp"]),
                metadata=msg["metadata"]
            )
            for msg in messages
        ]
        
        return ConversationHistoryResponse(
            success=True,
            conversation_id=conversation_id,
            messages=message_history,
            total_messages=len(message_history)
        )
        
    except Exception as e:
        logger.error(f"获取对话历史失败: {str(e)}")
        return ConversationHistoryResponse(
            success=False,
            conversation_id=conversation_id,
            messages=[],
            total_messages=0,
            error=str(e)
        )


@router.post("/conversations/reset", response_model=ConversationResetResponse)
async def reset_conversation(request: ConversationResetRequest):
    """
    重置对话状态
    """
    try:
        success = await workflow.reset_conversation(request.conversation_id)
        
        if success:
            return ConversationResetResponse(
                success=True,
                conversation_id=request.conversation_id,
                message="对话已成功重置"
            )
        else:
            return ConversationResetResponse(
                success=False,
                conversation_id=request.conversation_id,
                message="对话重置失败",
                error="无法重置对话状态"
            )
            
    except Exception as e:
        logger.error(f"重置对话失败: {str(e)}")
        return ConversationResetResponse(
            success=False,
            conversation_id=request.conversation_id,
            message="对话重置失败",
            error=str(e)
        )


@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    健康检查端点
    """
    try:
        uptime = datetime.now() - app_start_time
        uptime_str = str(uptime).split('.')[0]  # 移除微秒
        
        # 检查各组件状态
        components = {
            "workflow": "healthy",
            "memory": "healthy",
            "agents": "healthy"
        }
        
        # 简单的组件健康检查
        try:
            # 测试工作流是否正常
            test_result = await workflow.process_user_message(
                conversation_id="health_check",
                user_id="system",
                message="健康检查"
            )
            if not test_result["success"]:
                components["workflow"] = "unhealthy"
        except Exception:
            components["workflow"] = "unhealthy"
        
        overall_status = "healthy" if all(
            status == "healthy" for status in components.values()
        ) else "unhealthy"
        
        return HealthCheckResponse(
            status=overall_status,
            timestamp=datetime.now(),
            version=settings.APP_VERSION,
            uptime=uptime_str,
            components=components
        )
        
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"健康检查失败: {str(e)}"
        )


@router.get("/agents/status", response_model=AgentStatusResponse)
async def get_agent_status():
    """
    获取智能体状态信息
    """
    try:
        agents_info = {
            "receptionist": {
                "name": "接待员",
                "status": "active",
                "description": "负责用户接待、意图识别和路由决策",
                "capabilities": ["意图分类", "用户档案查询", "路由决策"]
            },
            "technical_expert": {
                "name": "技术专家",
                "status": "active",
                "description": "负责技术问题诊断和解决方案提供",
                "capabilities": ["技术诊断", "知识库查询", "解决方案生成", "问题升级"]
            },
            "business_expert": {
                "name": "业务专员",
                "status": "active",
                "description": "负责业务问题处理和订单管理",
                "capabilities": ["订单查询", "退款处理", "套餐升级", "工单创建"]
            }
        }
        
        # 统计活跃对话数（简化实现）
        active_conversations = len(conversation_metrics)
        
        return AgentStatusResponse(
            success=True,
            agents=agents_info,
            total_agents=len(agents_info),
            active_conversations=active_conversations
        )
        
    except Exception as e:
        logger.error(f"获取智能体状态失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取智能体状态失败: {str(e)}"
        )


@router.get("/metrics", response_model=SystemMetricsResponse)
async def get_system_metrics():
    """
    获取系统指标
    """
    try:
        # 计算基本指标
        total_conversations = len(conversation_metrics)
        active_conversations = sum(
            1 for metrics in conversation_metrics.values()
            if metrics.get("last_activity", datetime.min) > datetime.now() - timedelta(hours=1)
        )
        
        # 计算平均响应时间（模拟数据）
        avg_response_time = sum(
            metrics.get("avg_response_time", 0.5)
            for metrics in conversation_metrics.values()
        ) / max(total_conversations, 1)
        
        metrics = {
            "total_conversations": total_conversations,
            "active_conversations": active_conversations,
            "avg_response_time_seconds": round(avg_response_time, 2),
            "uptime_seconds": int((datetime.now() - app_start_time).total_seconds()),
            "memory_usage_mb": 0,  # 实际实现中应获取真实内存使用
            "cpu_usage_percent": 0,  # 实际实现中应获取真实CPU使用
            "agent_distribution": {
                "receptionist": sum(1 for m in conversation_metrics.values() if m.get("current_agent") == "receptionist"),
                "technical_expert": sum(1 for m in conversation_metrics.values() if m.get("current_agent") == "technical_expert"),
                "business_expert": sum(1 for m in conversation_metrics.values() if m.get("current_agent") == "business_expert")
            }
        }
        
        return SystemMetricsResponse(
            success=True,
            metrics=metrics,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"获取系统指标失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取系统指标失败: {str(e)}"
        )


@router.post("/users/profile", response_model=UserProfileResponse)
async def update_user_profile(request: UserProfileRequest):
    """
    更新用户档案
    """
    try:
        profile_data = {
            "user_id": request.user_id,
            "name": request.name,
            "email": request.email,
            "phone": request.phone,
            "preferences": request.preferences or {},
            "tags": request.tags or [],
            "updated_at": datetime.now().isoformat()
        }
        
        # 存储用户档案（实际实现中应使用数据库）
        user_profiles[request.user_id] = profile_data
        
        return UserProfileResponse(
            success=True,
            user_profile=profile_data
        )
        
    except Exception as e:
        logger.error(f"更新用户档案失败: {str(e)}")
        return UserProfileResponse(
            success=False,
            user_profile={},
            error=str(e)
        )


@router.get("/users/{user_id}/profile", response_model=UserProfileResponse)
async def get_user_profile(user_id: str):
    """
    获取用户档案
    """
    try:
        profile = user_profiles.get(user_id)
        
        if profile:
            return UserProfileResponse(
                success=True,
                user_profile=profile
            )
        else:
            return UserProfileResponse(
                success=False,
                user_profile={},
                error="用户档案不存在"
            )
            
    except Exception as e:
        logger.error(f"获取用户档案失败: {str(e)}")
        return UserProfileResponse(
            success=False,
            user_profile={},
            error=str(e)
        )


@router.post("/chat/batch", response_model=BatchChatResponse)
async def batch_chat(request: BatchChatRequest, background_tasks: BackgroundTasks):
    """
    批量处理聊天请求
    """
    try:
        responses = []
        successful_requests = 0
        failed_requests = 0
        
        for chat_request in request.requests:
            try:
                # 生成对话ID（如果没有提供）
                conversation_id = chat_request.conversation_id or str(uuid.uuid4())
                
                # 处理消息
                result = await workflow.process_user_message(
                    conversation_id=conversation_id,
                    user_id=chat_request.user_id,
                    message=chat_request.message,
                    user_profile=chat_request.user_profile
                )
                
                if result["success"]:
                    responses.append(ChatResponse(
                        success=True,
                        response=result["response"],
                        agent_type=result["agent_type"],
                        conversation_id=result["conversation_id"],
                        metadata=result["metadata"],
                        conversation_ended=result.get("conversation_ended", False)
                    ))
                    successful_requests += 1
                else:
                    responses.append(ChatResponse(
                        success=False,
                        response=result.get("response", "系统错误"),
                        agent_type="system",
                        conversation_id=conversation_id,
                        error=result.get("error")
                    ))
                    failed_requests += 1
                    
            except Exception as e:
                responses.append(ChatResponse(
                    success=False,
                    response="处理请求时发生错误",
                    agent_type="system",
                    conversation_id=chat_request.conversation_id or "unknown",
                    error=str(e)
                ))
                failed_requests += 1
        
        return BatchChatResponse(
            success=True,
            responses=responses,
            total_requests=len(request.requests),
            successful_requests=successful_requests,
            failed_requests=failed_requests
        )
        
    except Exception as e:
        logger.error(f"批量聊天处理失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"批量聊天处理失败: {str(e)}"
        )


@router.get("/conversations/{conversation_id}/summary", response_model=ConversationSummaryResponse)
async def get_conversation_summary(conversation_id: str):
    """
    获取对话摘要
    """
    try:
        messages = await workflow.get_conversation_history(conversation_id)
        
        if not messages:
            return ConversationSummaryResponse(
                success=False,
                conversation_id=conversation_id,
                summary="",
                key_points=[],
                resolution_status="not_found",
                agent_handoffs=0,
                total_messages=0,
                duration="0",
                error="对话不存在"
            )
        
        # 简化的摘要生成逻辑
        user_messages = [msg for msg in messages if msg["message_type"] == "user"]
        agent_messages = [msg for msg in messages if msg["message_type"] == "agent"]
        
        # 统计智能体交接次数
        agent_types = [msg["agent_type"] for msg in agent_messages if msg["agent_type"]]
        agent_handoffs = len(set(agent_types)) - 1 if agent_types else 0
        
        # 计算对话持续时间
        if messages:
            start_time = datetime.fromisoformat(messages[0]["timestamp"])
            end_time = datetime.fromisoformat(messages[-1]["timestamp"])
            duration = str(end_time - start_time).split('.')[0]
        else:
            duration = "0"
        
        # 生成简单摘要
        summary = f"用户进行了{len(user_messages)}轮对话，涉及{len(set(agent_types))}个智能体。"
        
        # 提取关键要点
        key_points = []
        if user_messages:
            key_points.append(f"用户主要问题：{user_messages[0]['content'][:50]}...")
        if agent_messages:
            key_points.append(f"最终回复：{agent_messages[-1]['content'][:50]}...")
        
        # 判断解决状态
        resolution_status = "resolved" if any("解决" in msg["content"] for msg in agent_messages) else "pending"
        
        return ConversationSummaryResponse(
            success=True,
            conversation_id=conversation_id,
            summary=summary,
            key_points=key_points,
            resolution_status=resolution_status,
            agent_handoffs=agent_handoffs,
            total_messages=len(messages),
            duration=duration
        )
        
    except Exception as e:
        logger.error(f"获取对话摘要失败: {str(e)}")
        return ConversationSummaryResponse(
            success=False,
            conversation_id=conversation_id,
            summary="",
            key_points=[],
            resolution_status="error",
            agent_handoffs=0,
            total_messages=0,
            duration="0",
            error=str(e)
        )


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    提交用户反馈
    """
    try:
        feedback_id = str(uuid.uuid4())
        
        feedback_data = {
            "feedback_id": feedback_id,
            "conversation_id": request.conversation_id,
            "rating": request.rating,
            "feedback": request.feedback,
            "category": request.category,
            "submitted_at": datetime.now().isoformat()
        }
        
        # 存储反馈（实际实现中应使用数据库）
        feedback_storage[feedback_id] = feedback_data
        
        return FeedbackResponse(
            success=True,
            feedback_id=feedback_id,
            message="反馈提交成功，感谢您的宝贵意见！"
        )
        
    except Exception as e:
        logger.error(f"提交反馈失败: {str(e)}")
        return FeedbackResponse(
            success=False,
            feedback_id="",
            message="反馈提交失败",
            error=str(e)
        )


async def _record_conversation_metrics(conversation_id: str, user_id: str, event_type: str):
    """
    记录对话指标（后台任务）
    """
    try:
        if conversation_id not in conversation_metrics:
            conversation_metrics[conversation_id] = {
                "user_id": user_id,
                "created_at": datetime.now(),
                "message_count": 0,
                "current_agent": "receptionist",
                "avg_response_time": 0.5
            }
        
        metrics = conversation_metrics[conversation_id]
        metrics["last_activity"] = datetime.now()
        
        if event_type == "chat_request":
            metrics["message_count"] += 1
            
    except Exception as e:
        logger.error(f"记录对话指标失败: {str(e)}")


# 异常处理器
@router.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """HTTP异常处理器"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            error_code=str(exc.status_code),
            timestamp=datetime.now()
        ).dict()
    )


@router.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """通用异常处理器"""
    logger.error(f"未处理的异常: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="内部服务器错误",
            error_code="500",
            details={"exception": str(exc)},
            timestamp=datetime.now()
        ).dict()
    )