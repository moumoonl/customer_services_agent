import os
from typing import Optional
from pydantic import BaseSettings, Field
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Settings(BaseSettings):
    """应用配置类"""
    
    # OpenAI配置
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    
    # 数据库配置
    database_url: str = Field(..., env="DATABASE_URL")
    
    # Redis配置
    redis_url: str = Field(..., env="REDIS_URL")
    
    # 外部API配置
    order_system_api_url: str = Field(..., env="ORDER_SYSTEM_API_URL")
    order_system_api_key: str = Field(..., env="ORDER_SYSTEM_API_KEY")
    
    knowledge_base_api_url: str = Field(..., env="KNOWLEDGE_BASE_API_URL")
    knowledge_base_api_key: str = Field(..., env="KNOWLEDGE_BASE_API_KEY")
    
    ticket_system_api_url: str = Field(..., env="TICKET_SYSTEM_API_URL")
    ticket_system_api_key: str = Field(..., env="TICKET_SYSTEM_API_KEY")
    
    # 应用配置
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # 智能体配置
    max_conversation_history: int = Field(default=50, env="MAX_CONVERSATION_HISTORY")
    session_timeout_minutes: int = Field(default=30, env="SESSION_TIMEOUT_MINUTES")
    
    # API限制
    max_tool_calls_per_turn: int = Field(default=5, env="MAX_TOOL_CALLS_PER_TURN")
    api_rate_limit: int = Field(default=100, env="API_RATE_LIMIT")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings