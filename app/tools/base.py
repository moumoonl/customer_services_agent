import asyncio
import logging
from typing import Any, Dict, Optional, Callable
from functools import wraps
from datetime import datetime
import httpx
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ToolError(Exception):
    """工具调用异常"""
    def __init__(self, message: str, error_code: str = "TOOL_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class APIClient:
    """通用API客户端基类"""
    
    def __init__(self, base_url: str, api_key: str, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送HTTP请求"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=self.headers,
                    **kwargs
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error {e.response.status_code}: {e.response.text}")
                raise ToolError(f"API请求失败: {e.response.status_code}")
            except httpx.RequestError as e:
                logger.error(f"Request error: {str(e)}")
                raise ToolError(f"网络请求错误: {str(e)}")
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise ToolError(f"未知错误: {str(e)}")
    
    async def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """GET请求"""
        return await self._request("GET", endpoint, params=params)
    
    async def post(self, endpoint: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        """POST请求"""
        return await self._request("POST", endpoint, json=json_data)
    
    async def put(self, endpoint: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        """PUT请求"""
        return await self._request("PUT", endpoint, json=json_data)
    
    async def delete(self, endpoint: str) -> Dict[str, Any]:
        """DELETE请求"""
        return await self._request("DELETE", endpoint)


def tool_with_error_handling(func: Callable) -> Callable:
    """工具函数错误处理装饰器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            logger.info(f"调用工具: {func.__name__}")
            result = await func(*args, **kwargs)
            logger.info(f"工具 {func.__name__} 执行成功")
            return {
                "success": True,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except ToolError as e:
            logger.error(f"工具 {func.__name__} 执行失败: {e.message}")
            return {
                "success": False,
                "error": e.message,
                "error_code": e.error_code,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"工具 {func.__name__} 发生未知错误: {str(e)}")
            return {
                "success": False,
                "error": f"系统错误: {str(e)}",
                "error_code": "SYSTEM_ERROR",
                "timestamp": datetime.now().isoformat()
            }
    return wrapper


def validate_required_params(required_params: list) -> Callable:
    """参数验证装饰器"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 检查必需参数
            for param in required_params:
                if param not in kwargs or kwargs[param] is None:
                    raise ToolError(f"缺少必需参数: {param}", "MISSING_PARAMETER")
            return await func(*args, **kwargs)
        return wrapper
    return decorator