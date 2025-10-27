"""
FastAPI主应用程序
LangGraph-based Multi-role Intelligent Customer Service Decision System
"""

import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from app.config import settings
from app.api.routes import router
from app.api.schemas import ErrorResponse

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log') if settings.DEBUG else logging.NullHandler()
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("🚀 启动LangGraph多角色智能客服决策系统")
    logger.info(f"📊 调试模式: {settings.DEBUG}")
    logger.info(f"🔧 日志级别: {settings.LOG_LEVEL}")
    logger.info(f"🌐 允许的主机: {settings.ALLOWED_HOSTS}")
    
    try:
        # 初始化组件
        logger.info("🔧 初始化系统组件...")
        
        # 这里可以添加数据库连接、Redis连接等初始化逻辑
        # await init_database()
        # await init_redis()
        
        logger.info("✅ 系统组件初始化完成")
        
        yield
        
    except Exception as e:
        logger.error(f"❌ 系统启动失败: {str(e)}")
        raise
    finally:
        # 关闭时执行
        logger.info("🛑 关闭LangGraph多角色智能客服决策系统")
        
        # 这里可以添加清理逻辑
        # await cleanup_database()
        # await cleanup_redis()


# 创建FastAPI应用
app = FastAPI(
    title="LangGraph多角色智能客服决策系统",
    description="""
    基于LangGraph的多角色智能客服决策系统，支持：
    
    ## 核心功能
    * 🤖 **多智能体协作** - 接待员、技术专家、业务专员三角色协作
    * 🔄 **智能路由** - 基于用户意图和对话状态的智能路由决策
    * 💾 **状态管理** - 完整的对话状态持久化和上下文维护
    * 🛠️ **工具集成** - 丰富的外部API工具集成能力
    * 📊 **实时监控** - 系统健康状态和性能指标监控
    
    ## 智能体角色
    * **接待员** - 负责用户接待、意图识别和初步问题处理
    * **技术专家** - 专门处理技术问题、故障诊断和解决方案提供
    * **业务专员** - 处理订单、退款、套餐升级等业务相关问题
    
    ## API特性
    * RESTful API设计
    * 完整的请求/响应模式验证
    * 异步处理支持
    * 批量操作支持
    * 详细的错误处理和日志记录
    """,
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS if settings.ALLOWED_HOSTS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 添加可信主机中间件
if settings.ALLOWED_HOSTS != ["*"]:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )


# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """记录HTTP请求日志"""
    start_time = logger.info(f"📥 {request.method} {request.url}")
    
    try:
        response = await call_next(request)
        logger.info(f"📤 {request.method} {request.url} - {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"❌ {request.method} {request.url} - 错误: {str(e)}")
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                error="内部服务器错误",
                error_code="INTERNAL_SERVER_ERROR"
            ).dict()
        )


# 包含路由
app.include_router(router, prefix="/api/v1", tags=["客服系统"])


# 根路径
@app.get("/", tags=["系统信息"])
async def root():
    """系统根路径"""
    return {
        "message": "🤖 LangGraph多角色智能客服决策系统",
        "version": settings.APP_VERSION,
        "status": "运行中",
        "docs_url": "/docs" if settings.DEBUG else "文档已禁用",
        "features": [
            "多智能体协作",
            "智能路由决策", 
            "状态持久化",
            "工具集成",
            "实时监控"
        ]
    }


# 自定义OpenAPI模式
def custom_openapi():
    """自定义OpenAPI模式"""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="LangGraph多角色智能客服决策系统 API",
        version=settings.APP_VERSION,
        description=app.description,
        routes=app.routes,
    )
    
    # 添加自定义信息
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    
    # 添加服务器信息
    openapi_schema["servers"] = [
        {
            "url": "http://localhost:8000",
            "description": "开发环境"
        },
        {
            "url": "https://api.example.com",
            "description": "生产环境"
        }
    ]
    
    # 添加标签描述
    openapi_schema["tags"] = [
        {
            "name": "客服系统",
            "description": "智能客服系统的核心API端点"
        },
        {
            "name": "系统信息",
            "description": "系统状态和信息查询"
        }
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# 全局异常处理器
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """404错误处理器"""
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(
            error="请求的资源不存在",
            error_code="NOT_FOUND",
            details={"path": str(request.url)}
        ).dict()
    )


@app.exception_handler(422)
async def validation_exception_handler(request: Request, exc):
    """请求验证错误处理器"""
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            error="请求参数验证失败",
            error_code="VALIDATION_ERROR",
            details={"errors": exc.errors() if hasattr(exc, 'errors') else str(exc)}
        ).dict()
    )


@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc):
    """内部服务器错误处理器"""
    logger.error(f"内部服务器错误: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="内部服务器错误",
            error_code="INTERNAL_SERVER_ERROR"
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 直接启动应用程序")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=settings.DEBUG
    )