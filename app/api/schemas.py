"""
API请求和响应模式定义
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class ChatRequest(BaseModel):
    """聊天请求模式"""
    message: str = Field(..., description="用户消息内容", min_length=1, max_length=2000)
    user_id: str = Field(..., description="用户ID")
    conversation_id: Optional[str] = Field(None, description="对话ID，如果为空则创建新对话")
    user_profile: Optional[Dict[str, Any]] = Field(None, description="用户档案信息")


class ChatResponse(BaseModel):
    """聊天响应模式"""
    success: bool = Field(..., description="请求是否成功")
    response: str = Field(..., description="智能体回复内容")
    agent_type: str = Field(..., description="处理消息的智能体类型")
    conversation_id: str = Field(..., description="对话ID")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="额外的元数据")
    conversation_ended: bool = Field(default=False, description="对话是否结束")
    error: Optional[str] = Field(None, description="错误信息")


class MessageHistory(BaseModel):
    """消息历史模式"""
    content: str = Field(..., description="消息内容")
    message_type: str = Field(..., description="消息类型：user/agent/system")
    agent_type: Optional[str] = Field(None, description="智能体类型")
    timestamp: datetime = Field(..., description="消息时间戳")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="消息元数据")


class ConversationHistoryResponse(BaseModel):
    """对话历史响应模式"""
    success: bool = Field(..., description="请求是否成功")
    conversation_id: str = Field(..., description="对话ID")
    messages: List[MessageHistory] = Field(..., description="消息历史列表")
    total_messages: int = Field(..., description="消息总数")
    error: Optional[str] = Field(None, description="错误信息")


class ConversationResetRequest(BaseModel):
    """对话重置请求模式"""
    conversation_id: str = Field(..., description="要重置的对话ID")


class ConversationResetResponse(BaseModel):
    """对话重置响应模式"""
    success: bool = Field(..., description="重置是否成功")
    conversation_id: str = Field(..., description="对话ID")
    message: str = Field(..., description="操作结果消息")
    error: Optional[str] = Field(None, description="错误信息")


class HealthCheckResponse(BaseModel):
    """健康检查响应模式"""
    status: str = Field(..., description="服务状态")
    timestamp: datetime = Field(..., description="检查时间")
    version: str = Field(..., description="应用版本")
    uptime: str = Field(..., description="运行时间")
    components: Dict[str, str] = Field(..., description="组件状态")


class ErrorResponse(BaseModel):
    """错误响应模式"""
    success: bool = Field(default=False, description="请求是否成功")
    error: str = Field(..., description="错误信息")
    error_code: Optional[str] = Field(None, description="错误代码")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误时间")


class AgentStatusResponse(BaseModel):
    """智能体状态响应模式"""
    success: bool = Field(..., description="请求是否成功")
    agents: Dict[str, Dict[str, Any]] = Field(..., description="智能体状态信息")
    total_agents: int = Field(..., description="智能体总数")
    active_conversations: int = Field(..., description="活跃对话数")


class SystemMetricsResponse(BaseModel):
    """系统指标响应模式"""
    success: bool = Field(..., description="请求是否成功")
    metrics: Dict[str, Any] = Field(..., description="系统指标")
    timestamp: datetime = Field(..., description="指标时间戳")


class UserProfileRequest(BaseModel):
    """用户档案请求模式"""
    user_id: str = Field(..., description="用户ID")
    name: Optional[str] = Field(None, description="用户姓名")
    email: Optional[str] = Field(None, description="用户邮箱")
    phone: Optional[str] = Field(None, description="用户电话")
    preferences: Optional[Dict[str, Any]] = Field(None, description="用户偏好设置")
    tags: Optional[List[str]] = Field(None, description="用户标签")


class UserProfileResponse(BaseModel):
    """用户档案响应模式"""
    success: bool = Field(..., description="请求是否成功")
    user_profile: Dict[str, Any] = Field(..., description="用户档案信息")
    error: Optional[str] = Field(None, description="错误信息")


class BatchChatRequest(BaseModel):
    """批量聊天请求模式"""
    requests: List[ChatRequest] = Field(..., description="批量聊天请求列表", max_items=10)


class BatchChatResponse(BaseModel):
    """批量聊天响应模式"""
    success: bool = Field(..., description="批量请求是否成功")
    responses: List[ChatResponse] = Field(..., description="批量响应列表")
    total_requests: int = Field(..., description="总请求数")
    successful_requests: int = Field(..., description="成功请求数")
    failed_requests: int = Field(..., description="失败请求数")


class ConversationSummaryResponse(BaseModel):
    """对话摘要响应模式"""
    success: bool = Field(..., description="请求是否成功")
    conversation_id: str = Field(..., description="对话ID")
    summary: str = Field(..., description="对话摘要")
    key_points: List[str] = Field(..., description="关键要点")
    resolution_status: str = Field(..., description="解决状态")
    agent_handoffs: int = Field(..., description="智能体交接次数")
    total_messages: int = Field(..., description="消息总数")
    duration: str = Field(..., description="对话持续时间")
    error: Optional[str] = Field(None, description="错误信息")


class FeedbackRequest(BaseModel):
    """反馈请求模式"""
    conversation_id: str = Field(..., description="对话ID")
    rating: int = Field(..., description="评分（1-5）", ge=1, le=5)
    feedback: Optional[str] = Field(None, description="反馈内容", max_length=1000)
    category: Optional[str] = Field(None, description="反馈类别")


class FeedbackResponse(BaseModel):
    """反馈响应模式"""
    success: bool = Field(..., description="反馈提交是否成功")
    feedback_id: str = Field(..., description="反馈ID")
    message: str = Field(..., description="操作结果消息")
    error: Optional[str] = Field(None, description="错误信息")