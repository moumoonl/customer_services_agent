from typing import Dict, List, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class AgentType(str, Enum):
    """智能体类型枚举"""
    RECEPTIONIST = "receptionist"  # 接待员
    TECHNICAL_EXPERT = "technical_expert"  # 技术专家
    BUSINESS_SPECIALIST = "business_specialist"  # 业务专员


class MessageType(str, Enum):
    """消息类型枚举"""
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"


class IssueStatus(str, Enum):
    """问题状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class Message(BaseModel):
    """对话消息模型"""
    id: str = Field(..., description="消息唯一标识")
    type: MessageType = Field(..., description="消息类型")
    content: str = Field(..., description="消息内容")
    sender: str = Field(..., description="发送者")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")


class Issue(BaseModel):
    """问题/工单模型"""
    id: str = Field(..., description="问题唯一标识")
    title: str = Field(..., description="问题标题")
    description: str = Field(..., description="问题描述")
    category: str = Field(..., description="问题分类")
    priority: Literal["low", "medium", "high", "urgent"] = Field(..., description="优先级")
    status: IssueStatus = Field(default=IssueStatus.PENDING, description="问题状态")
    assigned_agent: Optional[AgentType] = Field(None, description="分配的智能体")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    resolution: Optional[str] = Field(None, description="解决方案")


class UserProfile(BaseModel):
    """用户档案模型"""
    user_id: str = Field(..., description="用户ID")
    name: Optional[str] = Field(None, description="用户姓名")
    email: Optional[str] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, description="电话")
    vip_level: int = Field(default=0, description="VIP等级")
    history_issues: List[str] = Field(default_factory=list, description="历史问题ID列表")


class ConversationState(BaseModel):
    """对话状态模型 - LangGraph状态管理核心"""
    # 基础信息
    conversation_id: str = Field(..., description="对话唯一标识")
    user_id: str = Field(..., description="用户ID")
    
    # 对话历史
    conversation_history: List[Message] = Field(default_factory=list, description="对话历史")
    
    # 当前状态
    current_agent: AgentType = Field(default=AgentType.RECEPTIONIST, description="当前处理的智能体")
    
    # 问题管理
    resolved_issues: List[Issue] = Field(default_factory=list, description="已解决的问题")
    pending_actions: List[Dict[str, Any]] = Field(default_factory=list, description="待执行的操作")
    
    # 用户信息
    user_profile: Optional[UserProfile] = Field(None, description="用户档案")
    
    # 上下文信息
    context: Dict[str, Any] = Field(default_factory=dict, description="上下文信息")
    
    # 路由信息
    next_agent: Optional[AgentType] = Field(None, description="下一个智能体")
    routing_reason: Optional[str] = Field(None, description="路由原因")
    
    # 工具调用结果
    tool_results: Dict[str, Any] = Field(default_factory=dict, description="工具调用结果")
    
    # 会话元数据
    session_start: datetime = Field(default_factory=datetime.now, description="会话开始时间")
    last_activity: datetime = Field(default_factory=datetime.now, description="最后活动时间")
    is_active: bool = Field(default=True, description="会话是否活跃")
    
    def add_message(self, message: Message) -> None:
        """添加消息到对话历史"""
        self.conversation_history.append(message)
        self.last_activity = datetime.now()
    
    def get_recent_messages(self, count: int = 5) -> List[Message]:
        """获取最近的消息"""
        return self.conversation_history[-count:] if self.conversation_history else []
    
    def update_context(self, key: str, value: Any) -> None:
        """更新上下文信息"""
        self.context[key] = value
        self.last_activity = datetime.now()
    
    def set_next_agent(self, agent: AgentType, reason: str) -> None:
        """设置下一个智能体"""
        self.next_agent = agent
        self.routing_reason = reason
        self.last_activity = datetime.now()


class ToolCall(BaseModel):
    """工具调用模型"""
    tool_name: str = Field(..., description="工具名称")
    parameters: Dict[str, Any] = Field(..., description="工具参数")
    call_id: str = Field(..., description="调用ID")
    timestamp: datetime = Field(default_factory=datetime.now, description="调用时间")


class ToolResult(BaseModel):
    """工具调用结果模型"""
    call_id: str = Field(..., description="调用ID")
    success: bool = Field(..., description="是否成功")
    result: Any = Field(..., description="结果数据")
    error: Optional[str] = Field(None, description="错误信息")
    timestamp: datetime = Field(default_factory=datetime.now, description="返回时间")


class AgentResponse(BaseModel):
    """智能体响应模型"""
    agent_type: AgentType = Field(..., description="智能体类型")
    message: str = Field(..., description="响应消息")
    tool_calls: List[ToolCall] = Field(default_factory=list, description="工具调用列表")
    next_agent: Optional[AgentType] = Field(None, description="建议的下一个智能体")
    confidence: float = Field(default=1.0, description="置信度")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")