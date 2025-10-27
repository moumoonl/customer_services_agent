"""
API端点测试
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestHealthEndpoint:
    """健康检查端点测试"""
    
    def test_health_check(self):
        """测试健康检查端点"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "uptime" in data
        assert "components" in data

class TestChatEndpoint:
    """聊天端点测试"""
    
    def test_chat_basic(self):
        """测试基本聊天功能"""
        response = client.post(
            "/api/v1/chat",
            json={
                "message": "你好",
                "user_id": "test_user",
                "conversation_id": "test_conv"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "agent_type" in data
        assert "conversation_id" in data
    
    def test_chat_missing_message(self):
        """测试缺少消息的情况"""
        response = client.post(
            "/api/v1/chat",
            json={
                "user_id": "test_user"
            }
        )
        assert response.status_code == 422
    
    def test_chat_technical_issue(self):
        """测试技术问题路由"""
        response = client.post(
            "/api/v1/chat",
            json={
                "message": "我的系统无法登录",
                "user_id": "test_user",
                "conversation_id": "test_conv_tech"
            }
        )
        assert response.status_code == 200
        data = response.json()
        # 应该路由到技术专家或包含技术相关回复
        assert "message" in data
    
    def test_chat_business_issue(self):
        """测试业务问题路由"""
        response = client.post(
            "/api/v1/chat",
            json={
                "message": "我要申请退款",
                "user_id": "test_user",
                "conversation_id": "test_conv_business"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

class TestConversationEndpoints:
    """对话管理端点测试"""
    
    def test_conversation_history(self):
        """测试对话历史查询"""
        # 先发送一条消息
        client.post(
            "/api/v1/chat",
            json={
                "message": "测试消息",
                "user_id": "test_user",
                "conversation_id": "test_history"
            }
        )
        
        # 查询历史
        response = client.get("/api/v1/conversations/test_history/history")
        assert response.status_code == 200
        data = response.json()
        assert "messages" in data
        assert len(data["messages"]) > 0
    
    def test_conversation_reset(self):
        """测试对话重置"""
        response = client.post(
            "/api/v1/conversations/reset",
            json={"conversation_id": "test_reset"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

class TestMetricsEndpoint:
    """指标端点测试"""
    
    def test_metrics(self):
        """测试系统指标"""
        response = client.get("/api/v1/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "total_conversations" in data
        assert "active_conversations" in data
        assert "average_response_time" in data

class TestAgentStatusEndpoint:
    """智能体状态端点测试"""
    
    def test_agent_status(self):
        """测试智能体状态"""
        response = client.get("/api/v1/agents/status")
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "active_conversations" in data
        
        # 检查是否包含所有智能体
        agent_types = [agent["type"] for agent in data["agents"]]
        assert "receptionist" in agent_types
        assert "technical_expert" in agent_types
        assert "business_expert" in agent_types

class TestBatchEndpoint:
    """批量处理端点测试"""
    
    def test_batch_chat(self):
        """测试批量聊天"""
        response = client.post(
            "/api/v1/chat/batch",
            json={
                "requests": [
                    {
                        "message": "你好",
                        "user_id": "user1",
                        "conversation_id": "conv1"
                    },
                    {
                        "message": "查询订单",
                        "user_id": "user2",
                        "conversation_id": "conv2"
                    }
                ]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "responses" in data
        assert len(data["responses"]) == 2

class TestUserProfileEndpoints:
    """用户画像端点测试"""
    
    def test_update_user_profile(self):
        """测试更新用户画像"""
        response = client.post(
            "/api/v1/users/profile",
            json={
                "user_id": "test_user",
                "name": "测试用户",
                "email": "test@example.com",
                "preferences": {"language": "zh"}
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
    
    def test_get_user_profile(self):
        """测试获取用户画像"""
        # 先更新用户画像
        client.post(
            "/api/v1/users/profile",
            json={
                "user_id": "test_user_get",
                "name": "测试用户",
                "email": "test@example.com"
            }
        )
        
        # 获取用户画像
        response = client.get("/api/v1/users/test_user_get/profile")
        assert response.status_code == 200
        data = response.json()
        assert "profile" in data
        assert data["profile"]["name"] == "测试用户"

class TestFeedbackEndpoint:
    """反馈端点测试"""
    
    def test_submit_feedback(self):
        """测试提交反馈"""
        response = client.post(
            "/api/v1/feedback",
            json={
                "conversation_id": "test_feedback",
                "rating": 5,
                "comment": "服务很好",
                "user_id": "test_user"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

class TestErrorHandling:
    """错误处理测试"""
    
    def test_404_error(self):
        """测试404错误"""
        response = client.get("/api/v1/nonexistent")
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
    
    def test_invalid_json(self):
        """测试无效JSON"""
        response = client.post(
            "/api/v1/chat",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422