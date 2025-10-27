"""
业务专员智能体工具集
负责订单查询、退款处理、套餐升级、工单创建等业务操作
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.tools.base import tool_with_error_handling, validate_required_params, ToolError, APIClient
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OrderSystemClient(APIClient):
    """订单系统API客户端"""
    
    def __init__(self):
        super().__init__(
            base_url=settings.order_system_api_url,
            api_key=settings.order_system_api_key
        )


class TicketSystemClient(APIClient):
    """工单系统API客户端"""
    
    def __init__(self):
        super().__init__(
            base_url=settings.ticket_system_api_url,
            api_key=settings.ticket_system_api_key
        )


@tool_with_error_handling
@validate_required_params(["user_id"])
async def query_order_system(user_id: str, order_id: Optional[str] = None, 
                           status: Optional[str] = None, limit: int = 10) -> Dict[str, Any]:
    """
    查询订单系统
    
    Args:
        user_id: 用户ID
        order_id: 订单ID（可选）
        status: 订单状态（可选）
        limit: 返回结果数量限制
    
    Returns:
        订单查询结果
    """
    # 模拟订单数据
    mock_orders = {
        "user_001": [
            {
                "order_id": "ORD_001",
                "product_name": "高级套餐",
                "amount": 299.00,
                "status": "completed",
                "order_date": "2023-11-15T10:30:00",
                "payment_method": "支付宝",
                "delivery_status": "已完成"
            },
            {
                "order_id": "ORD_002", 
                "product_name": "基础套餐",
                "amount": 99.00,
                "status": "pending",
                "order_date": "2023-12-01T09:20:00",
                "payment_method": "微信支付",
                "delivery_status": "处理中"
            }
        ],
        "user_002": [
            {
                "order_id": "ORD_003",
                "product_name": "专业套餐", 
                "amount": 599.00,
                "status": "completed",
                "order_date": "2023-10-20T14:15:00",
                "payment_method": "银行卡",
                "delivery_status": "已完成"
            }
        ]
    }
    
    user_orders = mock_orders.get(user_id, [])
    
    # 根据条件过滤
    filtered_orders = user_orders
    if order_id:
        filtered_orders = [order for order in filtered_orders if order["order_id"] == order_id]
    if status:
        filtered_orders = [order for order in filtered_orders if order["status"] == status]
    
    # 限制结果数量
    filtered_orders = filtered_orders[:limit]
    
    return {
        "user_id": user_id,
        "total_orders": len(user_orders),
        "filtered_count": len(filtered_orders),
        "orders": filtered_orders,
        "query_timestamp": datetime.now().isoformat()
    }


@tool_with_error_handling
@validate_required_params(["order_id", "refund_reason"])
async def process_refund_request(order_id: str, refund_reason: str, 
                               refund_amount: Optional[float] = None, 
                               user_id: Optional[str] = None) -> Dict[str, Any]:
    """
    处理退款请求
    
    Args:
        order_id: 订单ID
        refund_reason: 退款原因
        refund_amount: 退款金额（可选，默认全额）
        user_id: 用户ID
    
    Returns:
        退款处理结果
    """
    # 模拟退款处理逻辑
    refund_id = f"REF_{order_id}_{int(datetime.now().timestamp())}"
    
    # 检查订单状态（模拟）
    order_info = {
        "order_id": order_id,
        "original_amount": 299.00,
        "status": "completed",
        "refundable": True,
        "refund_deadline": (datetime.now() + timedelta(days=7)).isoformat()
    }
    
    if not order_info["refundable"]:
        raise ToolError("该订单不支持退款", "REFUND_NOT_ALLOWED")
    
    # 计算退款金额
    if refund_amount is None:
        refund_amount = order_info["original_amount"]
    elif refund_amount > order_info["original_amount"]:
        raise ToolError("退款金额不能超过订单金额", "INVALID_REFUND_AMOUNT")
    
    # 退款处理时间预估
    processing_time = {
        "支付宝": "1-3个工作日",
        "微信支付": "1-3个工作日", 
        "银行卡": "3-7个工作日"
    }
    
    return {
        "refund_id": refund_id,
        "order_id": order_id,
        "refund_amount": refund_amount,
        "refund_reason": refund_reason,
        "status": "processing",
        "estimated_completion": processing_time.get("支付宝", "3-7个工作日"),
        "refund_method": "原路返回",
        "processing_timestamp": datetime.now().isoformat(),
        "tracking_number": refund_id
    }


@tool_with_error_handling
@validate_required_params(["user_id", "current_plan", "target_plan"])
async def upgrade_service_plan(user_id: str, current_plan: str, target_plan: str, 
                             effective_date: Optional[str] = None) -> Dict[str, Any]:
    """
    升级服务套餐
    
    Args:
        user_id: 用户ID
        current_plan: 当前套餐
        target_plan: 目标套餐
        effective_date: 生效日期
    
    Returns:
        升级结果
    """
    # 套餐信息
    plans = {
        "basic": {"name": "基础套餐", "price": 99.00, "features": ["基础功能", "邮件支持"]},
        "premium": {"name": "高级套餐", "price": 299.00, "features": ["高级功能", "电话支持", "优先处理"]},
        "professional": {"name": "专业套餐", "price": 599.00, "features": ["专业功能", "专属客服", "定制服务"]}
    }
    
    if current_plan not in plans or target_plan not in plans:
        raise ToolError("无效的套餐类型", "INVALID_PLAN")
    
    current_price = plans[current_plan]["price"]
    target_price = plans[target_plan]["price"]
    
    if target_price <= current_price:
        raise ToolError("只能升级到更高级的套餐", "INVALID_UPGRADE")
    
    upgrade_cost = target_price - current_price
    upgrade_id = f"UPG_{user_id}_{int(datetime.now().timestamp())}"
    
    if effective_date is None:
        effective_date = datetime.now().isoformat()
    
    return {
        "upgrade_id": upgrade_id,
        "user_id": user_id,
        "from_plan": plans[current_plan]["name"],
        "to_plan": plans[target_plan]["name"],
        "upgrade_cost": upgrade_cost,
        "effective_date": effective_date,
        "new_features": list(set(plans[target_plan]["features"]) - set(plans[current_plan]["features"])),
        "billing_cycle": "monthly",
        "confirmation_required": True,
        "upgrade_timestamp": datetime.now().isoformat()
    }


@tool_with_error_handling
@validate_required_params(["user_id", "issue_title", "issue_description"])
async def create_service_ticket(user_id: str, issue_title: str, issue_description: str,
                              priority: str = "medium", category: str = "general") -> Dict[str, Any]:
    """
    创建服务工单
    
    Args:
        user_id: 用户ID
        issue_title: 问题标题
        issue_description: 问题描述
        priority: 优先级
        category: 问题分类
    
    Returns:
        工单创建结果
    """
    ticket_id = f"TKT_{int(datetime.now().timestamp())}"
    
    # 根据优先级设置SLA
    sla_times = {
        "urgent": {"response": "15分钟", "resolution": "2小时"},
        "high": {"response": "1小时", "resolution": "8小时"},
        "medium": {"response": "4小时", "resolution": "24小时"},
        "low": {"response": "24小时", "resolution": "72小时"}
    }
    
    sla = sla_times.get(priority, sla_times["medium"])
    
    return {
        "ticket_id": ticket_id,
        "user_id": user_id,
        "title": issue_title,
        "description": issue_description,
        "priority": priority,
        "category": category,
        "status": "open",
        "assigned_agent": None,
        "sla_response_time": sla["response"],
        "sla_resolution_time": sla["resolution"],
        "created_timestamp": datetime.now().isoformat(),
        "estimated_resolution": (datetime.now() + timedelta(hours=24)).isoformat(),
        "tracking_url": f"https://support.example.com/tickets/{ticket_id}"
    }


@tool_with_error_handling
@validate_required_params(["user_id"])
async def check_account_balance(user_id: str) -> Dict[str, Any]:
    """
    查询账户余额
    
    Args:
        user_id: 用户ID
    
    Returns:
        账户余额信息
    """
    # 模拟账户数据
    mock_accounts = {
        "user_001": {
            "balance": 156.80,
            "currency": "CNY",
            "last_transaction": "2023-11-30T15:20:00",
            "pending_charges": 0.00,
            "available_balance": 156.80
        },
        "user_002": {
            "balance": 89.50,
            "currency": "CNY", 
            "last_transaction": "2023-12-01T09:15:00",
            "pending_charges": 29.90,
            "available_balance": 59.60
        }
    }
    
    account_info = mock_accounts.get(user_id, {
        "balance": 0.00,
        "currency": "CNY",
        "last_transaction": None,
        "pending_charges": 0.00,
        "available_balance": 0.00
    })
    
    return {
        "user_id": user_id,
        "account_balance": account_info["balance"],
        "available_balance": account_info["available_balance"],
        "pending_charges": account_info["pending_charges"],
        "currency": account_info["currency"],
        "last_transaction_date": account_info["last_transaction"],
        "balance_status": "sufficient" if account_info["available_balance"] > 0 else "insufficient",
        "query_timestamp": datetime.now().isoformat()
    }


@tool_with_error_handling
@validate_required_params(["user_id"])
async def get_billing_history(user_id: str, months: int = 6) -> Dict[str, Any]:
    """
    获取账单历史
    
    Args:
        user_id: 用户ID
        months: 查询月数
    
    Returns:
        账单历史记录
    """
    # 模拟账单数据
    mock_billing = {
        "user_001": [
            {
                "bill_id": "BILL_001",
                "billing_period": "2023-11",
                "amount": 299.00,
                "status": "paid",
                "due_date": "2023-11-30",
                "payment_date": "2023-11-15"
            },
            {
                "bill_id": "BILL_002",
                "billing_period": "2023-10", 
                "amount": 299.00,
                "status": "paid",
                "due_date": "2023-10-31",
                "payment_date": "2023-10-20"
            }
        ]
    }
    
    billing_history = mock_billing.get(user_id, [])
    
    # 计算统计信息
    total_amount = sum(bill["amount"] for bill in billing_history)
    paid_bills = [bill for bill in billing_history if bill["status"] == "paid"]
    
    return {
        "user_id": user_id,
        "billing_period_months": months,
        "total_bills": len(billing_history),
        "total_amount": total_amount,
        "paid_bills": len(paid_bills),
        "outstanding_amount": total_amount - sum(bill["amount"] for bill in paid_bills),
        "billing_history": billing_history,
        "query_timestamp": datetime.now().isoformat()
    }