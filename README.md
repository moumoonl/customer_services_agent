# 🤖 LangGraph多角色智能客服决策系统

基于LangGraph的多智能体协作客服系统，实现智能路由、状态管理和工具集成的完整解决方案。

## 📋 目录

- [系统概述](#系统概述)
- [核心特性](#核心特性)
- [系统架构](#系统架构)
- [智能体角色](#智能体角色)
- [快速开始](#快速开始)
- [API文档](#api文档)
- [配置说明](#配置说明)
- [开发指南](#开发指南)
- [部署指南](#部署指南)
- [测试](#测试)
- [故障排除](#故障排除)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

## 🎯 系统概述

LangGraph多角色智能客服决策系统是一个基于现代AI技术栈构建的智能客服解决方案，通过多智能体协作模式，为用户提供专业、高效的客服体验。

### 核心优势

- **🧠 智能决策**: 基于用户意图和上下文的智能路由决策
- **🤝 多角色协作**: 接待员、技术专家、业务专员三角色无缝协作
- **💾 状态持久化**: 完整的对话状态管理和上下文维护
- **🔧 工具集成**: 丰富的外部API和工具集成能力
- **📊 实时监控**: 系统健康状态和性能指标实时监控
- **🚀 高性能**: 异步处理架构，支持高并发访问

## ✨ 核心特性

### 🤖 多智能体系统
- **接待员智能体**: 负责用户接待、意图识别和初步问题分类
- **技术专家智能体**: 专门处理技术问题、故障诊断和解决方案提供
- **业务专员智能体**: 处理订单、退款、套餐升级等业务相关问题

### 🔄 智能路由系统
- 基于用户意图的自动路由
- 上下文感知的智能体切换
- 动态负载均衡和故障转移

### 💾 状态管理
- 完整的对话历史记录
- 跨智能体的状态共享
- 会话持久化和恢复

### 🛠️ 工具集成
- 知识库查询工具
- 订单系统集成
- 工单系统集成
- 用户画像分析

### 📊 监控与分析
- 实时系统健康监控
- 对话质量分析
- 性能指标统计
- 用户满意度反馈

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Web Layer                        │
├─────────────────────────────────────────────────────────────┤
│                    API Routes & Schemas                     │
├─────────────────────────────────────────────────────────────┤
│                  LangGraph Workflow Engine                  │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Receptionist│  │  Technical  │  │   Business Expert   │  │
│  │   Agent     │  │   Expert    │  │      Agent          │  │
│  │             │  │   Agent     │  │                     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                     Tool Integration Layer                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Knowledge   │  │   Order     │  │    Ticket System    │  │
│  │    Base     │  │   System    │  │      Tools          │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                    State Management                         │
│              (Conversation State & Context)                 │
└─────────────────────────────────────────────────────────────┘
```

## 👥 智能体角色

### 🎯 接待员智能体 (Receptionist Agent)
**职责**: 用户接待和初步问题处理
- 用户意图识别和分类
- 问题严重程度评估
- 智能路由决策
- 基础问题解答

**工具集**:
- `classify_user_intent`: 用户意图分析
- `get_user_profile`: 用户信息查询
- `get_user_history`: 历史记录获取
- `generate_greeting`: 个性化问候
- `route_to_agent`: 智能体路由

### 🔧 技术专家智能体 (Technical Expert Agent)
**职责**: 技术问题诊断和解决
- 技术故障诊断
- 解决方案提供
- 知识库查询
- 问题升级处理

**工具集**:
- `search_knowledge_base`: 知识库搜索
- `diagnose_technical_issue`: 技术诊断
- `provide_step_by_step_solution`: 解决方案
- `escalate_to_human`: 人工升级
- `check_system_status`: 系统状态检查
- `collect_diagnostic_info`: 诊断信息收集

### 💼 业务专员智能体 (Business Expert Agent)
**职责**: 业务问题处理和服务
- 订单查询和处理
- 退款和换货服务
- 套餐升级服务
- 账单和财务查询

**工具集**:
- `query_order_system`: 订单查询
- `process_refund_request`: 退款处理
- `upgrade_service_plan`: 套餐升级
- `create_service_ticket`: 工单创建
- `check_account_balance`: 余额查询
- `get_billing_history`: 账单历史

## 🚀 快速开始

### 环境要求

- Python 3.8+
- OpenAI API Key
- 8GB+ RAM (推荐)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd agent_project/agent1
```

2. **创建虚拟环境**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入必要的配置
# 至少需要配置 OPENAI_API_KEY
```

5. **启动服务**
```bash
# 开发模式
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或者直接运行
python app/main.py
```

6. **访问服务**
- API文档: http://localhost:8000/docs
- 系统状态: http://localhost:8000/api/v1/health
- 根路径: http://localhost:8000/

## 📚 API文档

### 核心端点

#### 💬 对话接口
```http
POST /api/v1/chat
Content-Type: application/json

{
  "message": "我的订单有问题",
  "user_id": "user123",
  "conversation_id": "conv456"
}
```

#### 📋 对话历史
```http
GET /api/v1/conversations/{conversation_id}/history
```

#### 🔄 重置对话
```http
POST /api/v1/conversations/reset
Content-Type: application/json

{
  "conversation_id": "conv456"
}
```

#### 🏥 健康检查
```http
GET /api/v1/health
```

#### 📊 系统指标
```http
GET /api/v1/metrics
```

### 批量处理

#### 📦 批量对话
```http
POST /api/v1/chat/batch
Content-Type: application/json

{
  "requests": [
    {
      "message": "查询订单状态",
      "user_id": "user1",
      "conversation_id": "conv1"
    },
    {
      "message": "申请退款",
      "user_id": "user2", 
      "conversation_id": "conv2"
    }
  ]
}
```

### 用户管理

#### 👤 用户画像
```http
POST /api/v1/users/profile
GET /api/v1/users/{user_id}/profile
```

### 反馈系统

#### 💭 提交反馈
```http
POST /api/v1/feedback
Content-Type: application/json

{
  "conversation_id": "conv456",
  "rating": 5,
  "comment": "服务很好",
  "user_id": "user123"
}
```

## ⚙️ 配置说明

### 环境变量配置

#### 必需配置
```env
# OpenAI配置
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4
```

#### 可选配置
```env
# 应用配置
DEBUG=true
LOG_LEVEL=INFO
ALLOWED_HOSTS=*

# 外部API
KNOWLEDGE_BASE_API_URL=https://api.example.com/knowledge
ORDER_SYSTEM_API_URL=https://api.example.com/orders
TICKET_SYSTEM_API_URL=https://api.example.com/tickets

# 功能开关
ENABLE_METRICS=true
ENABLE_FEEDBACK=true
ENABLE_BATCH_PROCESSING=true
```

### 智能体配置

可以通过修改 `app/config.py` 来调整智能体行为:

```python
# 智能体配置
DEFAULT_AGENT = "receptionist"
SESSION_TIMEOUT = 3600
MAX_CONVERSATION_HISTORY = 50
```

## 🛠️ 开发指南

### 项目结构

```
app/
├── __init__.py              # 应用包初始化
├── main.py                  # FastAPI应用入口
├── config.py                # 配置管理
├── models/                  # 数据模型
│   ├── __init__.py
│   └── state.py            # 状态管理模型
├── agents/                  # 智能体实现
│   ├── __init__.py
│   ├── base_agent.py       # 基础智能体类
│   ├── receptionist.py     # 接待员智能体
│   ├── technical_expert.py # 技术专家智能体
│   └── business_expert.py  # 业务专员智能体
├── tools/                   # 工具集成
│   ├── __init__.py
│   ├── base.py             # 基础工具类
│   ├── receptionist_tools.py
│   ├── technical_tools.py
│   └── business_tools.py
├── workflow/                # 工作流管理
│   ├── __init__.py
│   └── graph.py            # LangGraph工作流
└── api/                     # API层
    ├── __init__.py
    ├── routes.py           # 路由定义
    └── schemas.py          # API模式
```

### 添加新智能体

1. **创建智能体类**
```python
# app/agents/new_agent.py
from app.agents.base_agent import BaseAgent
from app.models.state import AgentType

class NewAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_type=AgentType.NEW_AGENT,
            system_prompt="你是一个新的智能体..."
        )
        self._register_tools()
    
    def _register_tools(self):
        # 注册工具
        pass
```

2. **创建专用工具**
```python
# app/tools/new_agent_tools.py
from app.tools.base import tool_with_error_handling

@tool_with_error_handling
def new_tool(param: str) -> dict:
    """新工具功能"""
    return {"result": "success"}
```

3. **更新工作流**
```python
# 在 app/workflow/graph.py 中添加新节点
```

### 添加新工具

1. **定义工具函数**
```python
@tool_with_error_handling
@validate_required_params(["param1", "param2"])
def my_new_tool(param1: str, param2: int) -> dict:
    """
    新工具的描述
    
    Args:
        param1: 参数1描述
        param2: 参数2描述
    
    Returns:
        dict: 返回结果
    """
    # 工具实现
    return {"status": "success"}
```

2. **注册到智能体**
```python
def _register_tools(self):
    self.tools["my_new_tool"] = my_new_tool
```

### 代码规范

- 使用 Black 进行代码格式化
- 使用 isort 进行导入排序
- 使用 flake8 进行代码检查
- 使用 mypy 进行类型检查

```bash
# 代码格式化
black app/
isort app/

# 代码检查
flake8 app/
mypy app/
```

## 🐳 部署指南

### Docker部署

1. **构建镜像**
```bash
docker build -t langgraph-customer-service .
```

2. **运行容器**
```bash
docker run -d \
  --name customer-service \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your-api-key \
  langgraph-customer-service
```

### Docker Compose部署

```bash
# 启动完整服务栈
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 生产环境部署

1. **使用Gunicorn**
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

2. **使用Nginx反向代理**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🧪 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_agents.py

# 生成覆盖率报告
pytest --cov=app --cov-report=html
```

### 测试用例示例

```python
import pytest
from app.agents.receptionist import ReceptionistAgent

@pytest.mark.asyncio
async def test_receptionist_greeting():
    agent = ReceptionistAgent()
    response = await agent.process_message(
        "你好", 
        conversation_state=ConversationState()
    )
    assert "欢迎" in response.message
```

## 🔧 故障排除

### 常见问题

#### 1. OpenAI API连接失败
```
错误: OpenAI API connection failed
解决: 检查API密钥和网络连接
```

#### 2. 内存不足
```
错误: Out of memory
解决: 增加系统内存或调整MAX_CONVERSATION_HISTORY
```

#### 3. 工具调用失败
```
错误: Tool execution failed
解决: 检查外部API配置和网络连接
```

### 日志分析

```bash
# 查看应用日志
tail -f app.log

# 查看错误日志
grep "ERROR" app.log

# 查看特定智能体日志
grep "ReceptionistAgent" app.log
```

### 性能优化

1. **调整并发数**
```python
# 在config.py中调整
MAX_CONCURRENT_REQUESTS = 100
```

2. **启用缓存**
```python
# 启用Redis缓存
ENABLE_CACHE = True
REDIS_URL = "redis://localhost:6379"
```

3. **优化模型参数**
```python
# 调整OpenAI参数
OPENAI_TEMPERATURE = 0.3  # 降低随机性
OPENAI_MAX_TOKENS = 1000  # 减少token使用
```

## 🤝 贡献指南

### 贡献流程

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

### 代码贡献规范

- 遵循现有代码风格
- 添加适当的测试用例
- 更新相关文档
- 确保所有测试通过

### 问题报告

使用GitHub Issues报告问题时，请包含:
- 详细的问题描述
- 复现步骤
- 期望行为
- 实际行为
- 环境信息

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - 强大的LLM应用框架
- [LangGraph](https://github.com/langchain-ai/langgraph) - 多智能体工作流引擎
- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Web框架
- [OpenAI](https://openai.com/) - 提供强大的AI模型

## 📞 联系我们

- 项目主页: [GitHub Repository](https://github.com/your-username/langgraph-customer-service)
- 问题反馈: [GitHub Issues](https://github.com/your-username/langgraph-customer-service/issues)
- 邮箱: your-email@example.com

---

**🎉 感谢使用LangGraph多角色智能客服决策系统！**