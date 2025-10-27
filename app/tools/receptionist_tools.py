"""
接待员智能体工具集
负责用户接待、意图识别、问题分类和初步路由
"""

import logging
from typing import Dict, Any, List, Optional
from app.tools.base import tool_with_error_handling, validate_required_params, ToolError
from app.models.state import AgentType, IssueStatus

logger = logging.getLogger(__name__)


@tool_with_error_handling
@validate_required_params(["user_message"])
async def classify_user_intent(user_message: str, conversation_history: Optional[List] = None) -> Dict[str, Any]:
    """
    分析用户意图和问题分类
    
    Args:
        user_message: 用户消息
        conversation_history: 对话历史
    
    Returns:
        分类结果包含意图、分类、优先级等信息
    """
    # 简化的意图分类逻辑（实际项目中会使用LLM进行分类）
    intent_keywords = {
        "technical": ["故障", "bug", "错误", "无法使用", "不能", "坏了", "技术问题"],
        "business": ["退款", "订单", "套餐", "升级", "账单", "费用", "服务"],
        "general": ["咨询", "了解", "怎么", "如何", "什么是"]
    }
    
    priority_keywords = {
        "urgent": ["紧急", "立即", "马上", "重要"],
        "high": ["尽快", "着急", "问题严重"],
        "medium": ["一般", "普通"],
        "low": ["不急", "有时间"]
    }
    
    user_message_lower = user_message.lower()
    
    # 意图分类
    intent = "general"
    for intent_type, keywords in intent_keywords.items():
        if any(keyword in user_message_lower for keyword in keywords):
            intent = intent_type
            break
    
    # 优先级判断
    priority = "medium"
    for priority_level, keywords in priority_keywords.items():
        if any(keyword in user_message_lower for keyword in keywords):
            priority = priority_level
            break
    
    # 建议的智能体
    suggested_agent = AgentType.RECEPTIONIST
    if intent == "technical":
        suggested_agent = AgentType.TECHNICAL_EXPERT
    elif intent == "business":
        suggested_agent = AgentType.BUSINESS_SPECIALIST
    
    return {
        "intent": intent,
        "category": intent,
        "priority": priority,
        "suggested_agent": suggested_agent.value,
        "confidence": 0.8,
        "keywords_found": [kw for kw in intent_keywords.get(intent, []) if kw in user_message_lower]
    }


@tool_with_error_handling
@validate_required_params(["user_id"])
async def get_user_profile(user_id: str) -> Dict[str, Any]:
    """
    获取用户档案信息
    
    Args:
        user_id: 用户ID
    
    Returns:
        用户档案信息
    """
    # 模拟用户数据（实际项目中会从数据库获取）
    mock_users = {
        "user_001": {
            "user_id": "user_001",
            "name": "张三",
            "email": "zhangsan@example.com",
            "phone": "13800138000",
            "vip_level": 2,
            "registration_date": "2023-01-15",
            "total_orders": 15,
            "last_contact": "2023-11-20"
        },
        "user_002": {
            "user_id": "user_002",
            "name": "李四",
            "email": "lisi@example.com",
            "phone": "13900139000",
            "vip_level": 1,
            "registration_date": "2023-06-10",
            "total_orders": 5,
            "last_contact": "2023-12-01"
        }
    }
    
    user_profile = mock_users.get(user_id)
    if not user_profile:
        # 创建新用户档案
        user_profile = {
            "user_id": user_id,
            "name": None,
            "email": None,
            "phone": None,
            "vip_level": 0,
            "registration_date": None,
            "total_orders": 0,
            "last_contact": None,
            "is_new_user": True
        }
    
    return user_profile


@tool_with_error_handling
@validate_required_params(["user_id"])
async def get_user_history(user_id: str, limit: int = 10) -> Dict[str, Any]:
    """
    获取用户历史问题和对话记录
    
    Args:
        user_id: 用户ID
        limit: 返回记录数量限制
    
    Returns:
        用户历史记录
    """
    # 模拟历史数据
    mock_history = {
        "user_001": [
            {
                "issue_id": "issue_001",
                "title": "订单支付问题",
                "category": "business",
                "status": "resolved",
                "created_at": "2023-11-15T10:30:00",
                "resolved_at": "2023-11-15T11:00:00"
            },
            {
                "issue_id": "issue_002",
                "title": "APP无法登录",
                "category": "technical",
                "status": "resolved",
                "created_at": "2023-10-20T14:20:00",
                "resolved_at": "2023-10-20T15:30:00"
            }
        ]
    }
    
    history = mock_history.get(user_id, [])
    return {
        "user_id": user_id,
        "total_issues": len(history),
        "recent_issues": history[:limit],
        "frequent_categories": ["business", "technical"] if history else []
    }


@tool_with_error_handling
@validate_required_params(["greeting_type"])
async def generate_greeting(greeting_type: str = "default", user_name: Optional[str] = None, vip_level: int = 0) -> Dict[str, Any]:
    """
    生成个性化问候语
    
    Args:
        greeting_type: 问候类型 (default, returning, vip)
        user_name: 用户姓名
        vip_level: VIP等级
    
    Returns:
        问候语内容
    """
    greetings = {
        "default": "您好！欢迎使用智能客服系统，我是您的专属接待员。请问有什么可以帮助您的吗？",
        "returning": f"欢迎回来{f'，{user_name}' if user_name else ''}！很高兴再次为您服务，请问今天遇到什么问题了吗？",
        "vip": f"尊敬的VIP{vip_level}级用户{f' {user_name}' if user_name else ''}，您好！我将为您提供优先服务，请问有什么需要帮助的吗？"
    }
    
    if vip_level >= 2:
        greeting_type = "vip"
    elif user_name:
        greeting_type = "returning"
    
    greeting = greetings.get(greeting_type, greetings["default"])
    
    return {
        "greeting": greeting,
        "greeting_type": greeting_type,
        "personalized": user_name is not None or vip_level > 0
    }


@tool_with_error_handling
@validate_required_params(["target_agent", "reason"])
async def route_to_agent(target_agent: str, reason: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    """
    路由到指定智能体
    
    Args:
        target_agent: 目标智能体
        reason: 路由原因
        context: 上下文信息
    
    Returns:
        路由结果
    """
    valid_agents = [agent.value for agent in AgentType]
    
    if target_agent not in valid_agents:
        raise ToolError(f"无效的智能体类型: {target_agent}")
    
    routing_messages = {
        AgentType.TECHNICAL_EXPERT.value: "我已经为您转接到技术专家，他们将帮助您解决技术问题。",
        AgentType.BUSINESS_SPECIALIST.value: "我已经为您转接到业务专员，他们将协助处理您的业务需求。"
    }
    
    return {
        "target_agent": target_agent,
        "routing_reason": reason,
        "routing_message": routing_messages.get(target_agent, "正在为您转接..."),
        "context_transferred": context or {},
        "routing_timestamp": "2023-12-01T10:30:00"
    }