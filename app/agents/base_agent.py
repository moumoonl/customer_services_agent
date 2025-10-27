"""
智能体基类
定义所有智能体的通用接口和行为
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.models.state import ConversationState, AgentResponse, AgentType
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, agent_type: AgentType, system_prompt: str):
        self.agent_type = agent_type
        self.system_prompt = system_prompt
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0.7
        )
        self.tools = self._register_tools()
    
    @abstractmethod
    def _register_tools(self) -> Dict[str, Any]:
        """注册智能体专用工具"""
        pass
    
    @abstractmethod
    async def process_message(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理用户消息"""
        pass
    
    def _build_conversation_context(self, state: ConversationState, user_message: str) -> List:
        """构建对话上下文"""
        messages = [SystemMessage(content=self.system_prompt)]
        
        # 添加历史对话（最近5轮）
        recent_messages = state.get_recent_messages(5)
        for msg in recent_messages:
            if msg.type == "user":
                messages.append(HumanMessage(content=msg.content))
            elif msg.type == "agent":
                messages.append(AIMessage(content=msg.content))
        
        # 添加当前用户消息
        messages.append(HumanMessage(content=user_message))
        
        return messages
    
    async def _call_llm(self, messages: List) -> str:
        """调用大语言模型"""
        try:
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"LLM调用失败: {str(e)}")
            return "抱歉，我遇到了一些技术问题，请稍后再试。"
    
    async def _execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """执行工具函数"""
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"未知工具: {tool_name}",
                "error_code": "UNKNOWN_TOOL"
            }
        
        try:
            tool_func = self.tools[tool_name]
            result = await tool_func(**kwargs)
            return result
        except Exception as e:
            logger.error(f"工具 {tool_name} 执行失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "error_code": "TOOL_EXECUTION_ERROR"
            }
    
    def _should_route_to_other_agent(self, user_message: str, state: ConversationState) -> Optional[AgentType]:
        """判断是否需要路由到其他智能体"""
        # 基础路由逻辑，子类可以重写
        return None
    
    def _format_response(self, content: str, next_agent: Optional[AgentType] = None, 
                        confidence: float = 1.0, metadata: Optional[Dict] = None) -> AgentResponse:
        """格式化响应"""
        return AgentResponse(
            agent_type=self.agent_type,
            message=content,
            next_agent=next_agent,
            confidence=confidence,
            metadata=metadata or {}
        )