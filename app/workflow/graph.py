"""
LangGraph工作流状态机
定义多智能体协作的工作流程和路由逻辑
"""

import logging
from typing import Dict, Any, Optional, List
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.models.state import ConversationState, AgentType, Message, MessageType
from app.agents.receptionist import ReceptionistAgent
from app.agents.technical_expert import TechnicalExpertAgent
from app.agents.business_expert import BusinessExpertAgent

logger = logging.getLogger(__name__)


class CustomerServiceWorkflow:
    """客服工作流状态机"""
    
    def __init__(self):
        self.receptionist = ReceptionistAgent()
        self.technical_expert = TechnicalExpertAgent()
        self.business_expert = BusinessExpertAgent()
        
        # 创建状态图
        self.workflow = self._create_workflow()
        self.memory = MemorySaver()
        
        # 编译工作流
        self.app = self.workflow.compile(checkpointer=self.memory)
    
    def _create_workflow(self) -> StateGraph:
        """创建工作流状态图"""
        workflow = StateGraph(ConversationState)
        
        # 添加节点
        workflow.add_node("receptionist", self._receptionist_node)
        workflow.add_node("technical_expert", self._technical_expert_node)
        workflow.add_node("business_expert", self._business_expert_node)
        workflow.add_node("end_conversation", self._end_conversation_node)
        
        # 设置入口点
        workflow.set_entry_point("receptionist")
        
        # 添加条件边
        workflow.add_conditional_edges(
            "receptionist",
            self._route_from_receptionist,
            {
                "technical_expert": "technical_expert",
                "business_expert": "business_expert",
                "end": "end_conversation",
                "continue": "receptionist"
            }
        )
        
        workflow.add_conditional_edges(
            "technical_expert",
            self._route_from_technical_expert,
            {
                "receptionist": "receptionist",
                "business_expert": "business_expert",
                "end": "end_conversation",
                "continue": "technical_expert"
            }
        )
        
        workflow.add_conditional_edges(
            "business_expert",
            self._route_from_business_expert,
            {
                "receptionist": "receptionist",
                "technical_expert": "technical_expert",
                "end": "end_conversation",
                "continue": "business_expert"
            }
        )
        
        # 结束节点
        workflow.add_edge("end_conversation", END)
        
        return workflow
    
    async def _receptionist_node(self, state: ConversationState) -> ConversationState:
        """接待员节点"""
        try:
            logger.info(f"接待员处理消息: {state.conversation_id}")
            
            # 获取最新的用户消息
            latest_message = state.get_latest_user_message()
            if not latest_message:
                logger.warning("没有找到用户消息")
                return state
            
            # 处理消息
            response = await self.receptionist.process_message(state, latest_message.content)
            
            # 添加响应到状态
            agent_message = Message(
                content=response.content,
                message_type=MessageType.AGENT,
                agent_type=AgentType.RECEPTIONIST,
                metadata=response.metadata
            )
            state.add_message(agent_message)
            
            # 更新当前智能体
            state.current_agent = AgentType.RECEPTIONIST
            
            # 更新路由信息
            if response.next_agent:
                state.next_agent = response.next_agent
                state.update_context("routing_reason", response.metadata.get("routing_reason"))
            
            return state
            
        except Exception as e:
            logger.error(f"接待员节点处理失败: {str(e)}")
            # 添加错误消息
            error_message = Message(
                content="抱歉，我遇到了一些技术问题，请稍后再试。",
                message_type=MessageType.AGENT,
                agent_type=AgentType.RECEPTIONIST
            )
            state.add_message(error_message)
            return state
    
    async def _technical_expert_node(self, state: ConversationState) -> ConversationState:
        """技术专家节点"""
        try:
            logger.info(f"技术专家处理消息: {state.conversation_id}")
            
            # 获取最新的用户消息
            latest_message = state.get_latest_user_message()
            if not latest_message:
                logger.warning("没有找到用户消息")
                return state
            
            # 处理消息
            response = await self.technical_expert.process_message(state, latest_message.content)
            
            # 添加响应到状态
            agent_message = Message(
                content=response.content,
                message_type=MessageType.AGENT,
                agent_type=AgentType.TECHNICAL_EXPERT,
                metadata=response.metadata
            )
            state.add_message(agent_message)
            
            # 更新当前智能体
            state.current_agent = AgentType.TECHNICAL_EXPERT
            
            # 更新路由信息
            if response.next_agent:
                state.next_agent = response.next_agent
                state.update_context("routing_reason", response.metadata.get("routing_reason"))
            
            return state
            
        except Exception as e:
            logger.error(f"技术专家节点处理失败: {str(e)}")
            # 添加错误消息
            error_message = Message(
                content="抱歉，我在处理您的技术问题时遇到了困难，让我为您转接到人工支持。",
                message_type=MessageType.AGENT,
                agent_type=AgentType.TECHNICAL_EXPERT
            )
            state.add_message(error_message)
            return state
    
    async def _business_expert_node(self, state: ConversationState) -> ConversationState:
        """业务专家节点"""
        try:
            logger.info(f"业务专家处理消息: {state.conversation_id}")
            
            # 获取最新的用户消息
            latest_message = state.get_latest_user_message()
            if not latest_message:
                logger.warning("没有找到用户消息")
                return state
            
            # 处理消息
            response = await self.business_expert.process_message(state, latest_message.content)
            
            # 添加响应到状态
            agent_message = Message(
                content=response.content,
                message_type=MessageType.AGENT,
                agent_type=AgentType.BUSINESS_EXPERT,
                metadata=response.metadata
            )
            state.add_message(agent_message)
            
            # 更新当前智能体
            state.current_agent = AgentType.BUSINESS_EXPERT
            
            # 更新路由信息
            if response.next_agent:
                state.next_agent = response.next_agent
                state.update_context("routing_reason", response.metadata.get("routing_reason"))
            
            return state
            
        except Exception as e:
            logger.error(f"业务专家节点处理失败: {str(e)}")
            # 添加错误消息
            error_message = Message(
                content="抱歉，我在处理您的业务请求时遇到了问题，请稍后再试或联系人工客服。",
                message_type=MessageType.AGENT,
                agent_type=AgentType.BUSINESS_EXPERT
            )
            state.add_message(error_message)
            return state
    
    async def _end_conversation_node(self, state: ConversationState) -> ConversationState:
        """结束对话节点"""
        logger.info(f"结束对话: {state.conversation_id}")
        
        # 添加结束消息
        end_message = Message(
            content="感谢您的咨询，如果还有其他问题，请随时联系我们！",
            message_type=MessageType.SYSTEM,
            metadata={"conversation_ended": True}
        )
        state.add_message(end_message)
        
        # 更新对话状态
        state.update_context("conversation_ended", True)
        
        return state
    
    def _route_from_receptionist(self, state: ConversationState) -> str:
        """从接待员路由"""
        # 检查是否需要路由到其他智能体
        if state.next_agent:
            next_agent = state.next_agent
            state.next_agent = None  # 清除路由标记
            
            if next_agent == AgentType.TECHNICAL_EXPERT:
                return "technical_expert"
            elif next_agent == AgentType.BUSINESS_EXPERT:
                return "business_expert"
        
        # 检查是否需要结束对话
        if self._should_end_conversation(state):
            return "end"
        
        # 检查是否需要继续当前智能体处理
        if self._should_continue_current_agent(state):
            return "continue"
        
        # 默认继续接待员处理
        return "continue"
    
    def _route_from_technical_expert(self, state: ConversationState) -> str:
        """从技术专家路由"""
        # 检查是否需要路由到其他智能体
        if state.next_agent:
            next_agent = state.next_agent
            state.next_agent = None  # 清除路由标记
            
            if next_agent == AgentType.RECEPTIONIST:
                return "receptionist"
            elif next_agent == AgentType.BUSINESS_EXPERT:
                return "business_expert"
        
        # 检查是否需要结束对话
        if self._should_end_conversation(state):
            return "end"
        
        # 检查是否需要继续当前智能体处理
        if self._should_continue_current_agent(state):
            return "continue"
        
        # 默认返回接待员
        return "receptionist"
    
    def _route_from_business_expert(self, state: ConversationState) -> str:
        """从业务专家路由"""
        # 检查是否需要路由到其他智能体
        if state.next_agent:
            next_agent = state.next_agent
            state.next_agent = None  # 清除路由标记
            
            if next_agent == AgentType.RECEPTIONIST:
                return "receptionist"
            elif next_agent == AgentType.TECHNICAL_EXPERT:
                return "technical_expert"
        
        # 检查是否需要结束对话
        if self._should_end_conversation(state):
            return "end"
        
        # 检查是否需要继续当前智能体处理
        if self._should_continue_current_agent(state):
            return "continue"
        
        # 默认返回接待员
        return "receptionist"
    
    def _should_end_conversation(self, state: ConversationState) -> bool:
        """判断是否应该结束对话"""
        # 检查上下文中的结束标记
        if state.context.get("conversation_ended"):
            return True
        
        # 检查最新消息是否包含结束意图
        latest_message = state.get_latest_user_message()
        if latest_message:
            end_keywords = ["再见", "谢谢", "没有了", "结束", "拜拜", "bye"]
            message_lower = latest_message.content.lower()
            if any(keyword in message_lower for keyword in end_keywords):
                return True
        
        # 检查对话轮数是否过多（防止无限循环）
        if len(state.messages) > 50:
            logger.warning(f"对话轮数过多，强制结束: {state.conversation_id}")
            return True
        
        return False
    
    def _should_continue_current_agent(self, state: ConversationState) -> bool:
        """判断是否应该继续当前智能体处理"""
        # 检查是否有待处理的工具调用
        latest_agent_message = state.get_latest_agent_message()
        if latest_agent_message and latest_agent_message.metadata:
            if latest_agent_message.metadata.get("requires_followup"):
                return True
        
        # 检查是否有未完成的任务
        if state.context.get("pending_actions"):
            return True
        
        return False
    
    async def process_user_message(self, conversation_id: str, user_id: str, 
                                 message: str, user_profile: Optional[Dict] = None) -> Dict[str, Any]:
        """处理用户消息"""
        try:
            # 创建或获取对话状态
            config = {"configurable": {"thread_id": conversation_id}}
            
            # 获取当前状态
            current_state = await self.app.aget_state(config)
            
            if current_state.values:
                # 现有对话
                state = ConversationState(**current_state.values)
            else:
                # 新对话
                state = ConversationState(
                    conversation_id=conversation_id,
                    user_id=user_id,
                    user_profile=user_profile or {}
                )
            
            # 添加用户消息
            user_message = Message(
                content=message,
                message_type=MessageType.USER
            )
            state.add_message(user_message)
            
            # 运行工作流
            result = await self.app.ainvoke(state.dict(), config)
            
            # 提取响应
            final_state = ConversationState(**result)
            latest_agent_message = final_state.get_latest_agent_message()
            
            return {
                "success": True,
                "response": latest_agent_message.content if latest_agent_message else "抱歉，我没有理解您的问题。",
                "agent_type": latest_agent_message.agent_type.value if latest_agent_message else "unknown",
                "conversation_id": conversation_id,
                "metadata": latest_agent_message.metadata if latest_agent_message else {},
                "conversation_ended": final_state.context.get("conversation_ended", False)
            }
            
        except Exception as e:
            logger.error(f"处理用户消息失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": "抱歉，系统遇到了问题，请稍后再试。",
                "conversation_id": conversation_id
            }
    
    async def get_conversation_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        """获取对话历史"""
        try:
            config = {"configurable": {"thread_id": conversation_id}}
            current_state = await self.app.aget_state(config)
            
            if not current_state.values:
                return []
            
            state = ConversationState(**current_state.values)
            
            return [
                {
                    "content": msg.content,
                    "message_type": msg.message_type.value,
                    "agent_type": msg.agent_type.value if msg.agent_type else None,
                    "timestamp": msg.timestamp.isoformat(),
                    "metadata": msg.metadata
                }
                for msg in state.messages
            ]
            
        except Exception as e:
            logger.error(f"获取对话历史失败: {str(e)}")
            return []
    
    async def reset_conversation(self, conversation_id: str) -> bool:
        """重置对话"""
        try:
            config = {"configurable": {"thread_id": conversation_id}}
            # 清除检查点
            await self.memory.adelete(config)
            return True
        except Exception as e:
            logger.error(f"重置对话失败: {str(e)}")
            return False