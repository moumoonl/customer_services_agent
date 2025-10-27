"""
接待员智能体
负责用户接待、意图识别、问题分类和路由决策
"""

import logging
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.models.state import ConversationState, AgentResponse, AgentType, Message, MessageType
from app.tools.receptionist_tools import (
    classify_user_intent, get_user_profile, get_user_history, 
    generate_greeting, route_to_agent
)

logger = logging.getLogger(__name__)


class ReceptionistAgent(BaseAgent):
    """接待员智能体"""
    
    def __init__(self):
        system_prompt = """
你是一个专业的智能客服接待员，负责：
1. 热情接待用户，提供个性化问候
2. 准确理解用户意图和问题分类
3. 根据问题类型决定是否需要转接到专业智能体
4. 为用户提供基础信息查询和简单问题解答

工作原则：
- 始终保持礼貌和专业
- 准确识别用户需求
- 及时转接复杂问题到专业智能体
- 为用户提供清晰的服务指引

当遇到以下情况时需要转接：
- 技术问题：转接到技术专家
- 业务问题（订单、退款、套餐）：转接到业务专员
- 复杂或紧急问题：转接到相应专家

请用友好、专业的语气与用户交流。
"""
        super().__init__(AgentType.RECEPTIONIST, system_prompt)
    
    def _register_tools(self) -> Dict[str, Any]:
        """注册接待员专用工具"""
        return {
            "classify_user_intent": classify_user_intent,
            "get_user_profile": get_user_profile,
            "get_user_history": get_user_history,
            "generate_greeting": generate_greeting,
            "route_to_agent": route_to_agent
        }
    
    async def process_message(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理用户消息"""
        try:
            # 1. 如果是新对话，生成个性化问候
            if len(state.conversation_history) == 0:
                return await self._handle_initial_greeting(state, user_message)
            
            # 2. 分析用户意图
            intent_result = await self._execute_tool(
                "classify_user_intent",
                user_message=user_message,
                conversation_history=state.conversation_history
            )
            
            if not intent_result["success"]:
                return self._format_response("抱歉，我无法理解您的问题，请您重新描述一下。")
            
            intent_data = intent_result["result"]
            
            # 3. 判断是否需要路由到其他智能体
            suggested_agent = intent_data.get("suggested_agent")
            if suggested_agent and suggested_agent != AgentType.RECEPTIONIST.value:
                return await self._handle_routing(state, user_message, intent_data)
            
            # 4. 处理接待员可以直接解决的问题
            return await self._handle_general_inquiry(state, user_message, intent_data)
            
        except Exception as e:
            logger.error(f"接待员处理消息失败: {str(e)}")
            return self._format_response("抱歉，我遇到了一些问题，请稍后再试。")
    
    async def _handle_initial_greeting(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理初始问候"""
        # 获取用户档案
        user_profile_result = await self._execute_tool("get_user_profile", user_id=state.user_id)
        
        greeting_type = "default"
        user_name = None
        vip_level = 0
        
        if user_profile_result["success"]:
            profile = user_profile_result["result"]
            user_name = profile.get("name")
            vip_level = profile.get("vip_level", 0)
            
            if not profile.get("is_new_user", False):
                greeting_type = "returning"
        
        # 生成个性化问候
        greeting_result = await self._execute_tool(
            "generate_greeting",
            greeting_type=greeting_type,
            user_name=user_name,
            vip_level=vip_level
        )
        
        if greeting_result["success"]:
            greeting = greeting_result["result"]["greeting"]
            
            # 分析用户的初始消息
            intent_result = await self._execute_tool(
                "classify_user_intent",
                user_message=user_message
            )
            
            if intent_result["success"]:
                intent_data = intent_result["result"]
                suggested_agent = intent_data.get("suggested_agent")
                
                if suggested_agent and suggested_agent != AgentType.RECEPTIONIST.value:
                    # 需要立即转接
                    routing_message = f"{greeting}\n\n我看到您咨询的是{intent_data.get('category', '专业')}问题，让我为您转接到专业人员。"
                    next_agent = AgentType(suggested_agent)
                    return self._format_response(routing_message, next_agent=next_agent)
            
            return self._format_response(f"{greeting}\n\n请问具体是什么问题呢？")
        
        return self._format_response("您好！欢迎使用智能客服系统，请问有什么可以帮助您的吗？")
    
    async def _handle_routing(self, state: ConversationState, user_message: str, intent_data: Dict) -> AgentResponse:
        """处理路由转接"""
        target_agent = intent_data["suggested_agent"]
        routing_reason = f"用户咨询{intent_data.get('category', '专业')}问题"
        
        routing_result = await self._execute_tool(
            "route_to_agent",
            target_agent=target_agent,
            reason=routing_reason,
            context={
                "user_message": user_message,
                "intent": intent_data.get("intent"),
                "priority": intent_data.get("priority"),
                "keywords": intent_data.get("keywords_found", [])
            }
        )
        
        if routing_result["success"]:
            routing_info = routing_result["result"]
            next_agent = AgentType(target_agent)
            
            return self._format_response(
                routing_info["routing_message"],
                next_agent=next_agent,
                metadata={"routing_context": routing_info["context_transferred"]}
            )
        
        return self._format_response("我正在为您寻找合适的专业人员，请稍等...")
    
    async def _handle_general_inquiry(self, state: ConversationState, user_message: str, intent_data: Dict) -> AgentResponse:
        """处理一般咨询"""
        # 构建对话上下文
        messages = self._build_conversation_context(state, user_message)
        
        # 添加意图分析结果到上下文
        context_message = f"用户意图分析：{intent_data.get('intent', '一般咨询')}，优先级：{intent_data.get('priority', 'medium')}"
        messages.append({"role": "system", "content": context_message})
        
        # 调用LLM生成回复
        response_content = await self._call_llm(messages)
        
        # 检查是否需要获取用户历史信息
        if "历史" in user_message or "之前" in user_message:
            history_result = await self._execute_tool("get_user_history", user_id=state.user_id)
            if history_result["success"]:
                history_info = history_result["result"]
                if history_info["recent_issues"]:
                    response_content += f"\n\n根据记录，您最近的问题包括：{', '.join([issue['title'] for issue in history_info['recent_issues'][:3]])}"
        
        return self._format_response(
            response_content,
            confidence=intent_data.get("confidence", 0.8),
            metadata={"intent_analysis": intent_data}
        )
    
    def _should_route_to_other_agent(self, user_message: str, state: ConversationState) -> Optional[AgentType]:
        """判断是否需要路由到其他智能体"""
        # 技术问题关键词
        technical_keywords = ["故障", "bug", "错误", "无法使用", "不能", "坏了", "技术问题", "登录不了", "崩溃"]
        
        # 业务问题关键词  
        business_keywords = ["退款", "订单", "套餐", "升级", "账单", "费用", "服务", "支付", "充值"]
        
        user_message_lower = user_message.lower()
        
        if any(keyword in user_message_lower for keyword in technical_keywords):
            return AgentType.TECHNICAL_EXPERT
        elif any(keyword in user_message_lower for keyword in business_keywords):
            return AgentType.BUSINESS_SPECIALIST
        
        return None