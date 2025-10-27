"""
业务专员智能体
负责业务问题处理、订单查询、退款处理、套餐升级等业务操作
"""

import logging
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.models.state import ConversationState, AgentResponse, AgentType
from app.tools.business_tools import (
    query_order_system, process_refund_request, upgrade_service_plan,
    create_service_ticket, check_account_balance, get_billing_history
)

logger = logging.getLogger(__name__)


class BusinessExpertAgent(BaseAgent):
    """业务专员智能体"""
    
    def __init__(self):
        system_prompt = """
你是一个专业的业务客服专员，负责：
1. 处理订单相关问题（查询、修改、取消）
2. 处理退款和售后服务
3. 协助用户进行套餐升级和服务变更
4. 查询账户余额和账单历史
5. 创建和跟踪服务工单

专业领域包括：
- 订单管理和查询
- 退款和售后处理
- 套餐升级和服务变更
- 账单和支付问题
- 服务工单管理
- 账户余额查询

工作原则：
- 准确理解用户的业务需求
- 提供清晰的操作指导
- 确保所有业务操作的合规性
- 及时处理用户的业务请求
- 保护用户的隐私和数据安全

在处理敏感业务操作时，需要：
- 验证用户身份
- 确认操作意图
- 提供操作结果反馈
- 记录操作日志

请用专业、友好的语气与用户交流，确保业务问题得到妥善解决。
"""
        super().__init__(AgentType.BUSINESS_EXPERT, system_prompt)
    
    def _register_tools(self) -> Dict[str, Any]:
        """注册业务专员专用工具"""
        return {
            "query_order_system": query_order_system,
            "process_refund_request": process_refund_request,
            "upgrade_service_plan": upgrade_service_plan,
            "create_service_ticket": create_service_ticket,
            "check_account_balance": check_account_balance,
            "get_billing_history": get_billing_history
        }
    
    async def process_message(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理用户消息"""
        try:
            # 1. 分析业务意图
            business_intent = self._analyze_business_intent(user_message)
            
            # 2. 根据意图路由到相应的处理方法
            if business_intent == "order_query":
                return await self._handle_order_query(state, user_message)
            elif business_intent == "refund_request":
                return await self._handle_refund_request(state, user_message)
            elif business_intent == "service_upgrade":
                return await self._handle_service_upgrade(state, user_message)
            elif business_intent == "account_balance":
                return await self._handle_account_balance(state, user_message)
            elif business_intent == "billing_history":
                return await self._handle_billing_history(state, user_message)
            elif business_intent == "service_ticket":
                return await self._handle_service_ticket(state, user_message)
            else:
                return await self._handle_general_business_inquiry(state, user_message)
                
        except Exception as e:
            logger.error(f"业务专员处理消息失败: {str(e)}")
            return self._format_response("抱歉，我在处理您的业务请求时遇到了问题，请稍后再试或联系人工客服。")
    
    def _analyze_business_intent(self, user_message: str) -> str:
        """分析业务意图"""
        message_lower = user_message.lower()
        
        # 订单查询相关关键词
        if any(keyword in message_lower for keyword in ["订单", "查询订单", "订单状态", "物流", "发货"]):
            return "order_query"
        
        # 退款相关关键词
        if any(keyword in message_lower for keyword in ["退款", "退货", "取消订单", "申请退款"]):
            return "refund_request"
        
        # 套餐升级相关关键词
        if any(keyword in message_lower for keyword in ["升级", "套餐", "服务升级", "变更套餐"]):
            return "service_upgrade"
        
        # 账户余额相关关键词
        if any(keyword in message_lower for keyword in ["余额", "账户余额", "剩余金额", "充值"]):
            return "account_balance"
        
        # 账单历史相关关键词
        if any(keyword in message_lower for keyword in ["账单", "消费记录", "扣费记录", "历史账单"]):
            return "billing_history"
        
        # 工单相关关键词
        if any(keyword in message_lower for keyword in ["工单", "投诉", "建议", "反馈"]):
            return "service_ticket"
        
        return "general_business"
    
    async def _handle_order_query(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理订单查询"""
        # 从消息中提取订单号
        order_id = self._extract_order_id(user_message)
        
        if not order_id:
            return self._format_response(
                "请提供您的订单号，我来帮您查询订单状态。\n\n"
                "订单号通常是以字母开头的数字组合，例如：ORD123456789"
            )
        
        # 查询订单系统
        query_result = await self._execute_tool(
            "query_order_system",
            user_id=state.user_id,
            order_id=order_id
        )
        
        if query_result["success"]:
            order_info = query_result["result"]
            
            response_content = f"**订单信息查询结果：**\n\n"
            response_content += f"• 订单号：{order_info['order_id']}\n"
            response_content += f"• 订单状态：{order_info['status']}\n"
            response_content += f"• 下单时间：{order_info['created_at']}\n"
            response_content += f"• 订单金额：¥{order_info['total_amount']}\n"
            
            if order_info.get("items"):
                response_content += f"\n**订单商品：**\n"
                for item in order_info["items"]:
                    response_content += f"• {item['name']} x{item['quantity']} - ¥{item['price']}\n"
            
            if order_info.get("shipping_info"):
                shipping = order_info["shipping_info"]
                response_content += f"\n**物流信息：**\n"
                response_content += f"• 收货地址：{shipping['address']}\n"
                response_content += f"• 物流状态：{shipping['status']}\n"
                if shipping.get("tracking_number"):
                    response_content += f"• 快递单号：{shipping['tracking_number']}\n"
            
            # 根据订单状态提供相应建议
            if order_info["status"] == "pending":
                response_content += "\n您的订单正在处理中，我们会尽快为您安排发货。"
            elif order_info["status"] == "shipped":
                response_content += "\n您的订单已发货，请注意查收。"
            elif order_info["status"] == "delivered":
                response_content += "\n您的订单已送达，如有问题请及时联系我们。"
            
            return self._format_response(
                response_content,
                confidence=0.95,
                metadata={"order_info": order_info}
            )
        else:
            return self._format_response(
                f"抱歉，未能找到订单号为 {order_id} 的订单信息。\n\n"
                "请检查订单号是否正确，或者联系人工客服获取帮助。"
            )
    
    async def _handle_refund_request(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理退款请求"""
        order_id = self._extract_order_id(user_message)
        
        if not order_id:
            return self._format_response(
                "请提供需要退款的订单号，我来帮您处理退款申请。\n\n"
                "同时请告诉我退款原因，这将有助于我们改进服务质量。"
            )
        
        # 提取退款原因
        refund_reason = self._extract_refund_reason(user_message)
        
        # 处理退款请求
        refund_result = await self._execute_tool(
            "process_refund_request",
            user_id=state.user_id,
            order_id=order_id,
            reason=refund_reason or "用户申请退款"
        )
        
        if refund_result["success"]:
            refund_info = refund_result["result"]
            
            response_content = f"**退款申请处理结果：**\n\n"
            response_content += f"• 退款申请号：{refund_info['refund_id']}\n"
            response_content += f"• 订单号：{refund_info['order_id']}\n"
            response_content += f"• 退款金额：¥{refund_info['refund_amount']}\n"
            response_content += f"• 申请状态：{refund_info['status']}\n"
            response_content += f"• 预计到账时间：{refund_info['estimated_completion']}\n\n"
            
            if refund_info["status"] == "approved":
                response_content += "您的退款申请已通过审核，退款将在预计时间内到账。\n"
                response_content += "退款将原路返回到您的支付账户。"
            elif refund_info["status"] == "pending":
                response_content += "您的退款申请正在审核中，我们会在1-2个工作日内处理完成。"
            
            return self._format_response(
                response_content,
                confidence=0.9,
                metadata={"refund_info": refund_info}
            )
        else:
            return self._format_response(
                "抱歉，退款申请处理失败。可能的原因：\n"
                "• 订单不符合退款条件\n"
                "• 订单号不存在\n"
                "• 系统暂时繁忙\n\n"
                "建议您联系人工客服获取详细帮助。"
            )
    
    async def _handle_service_upgrade(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理服务升级"""
        # 提取目标套餐
        target_plan = self._extract_target_plan(user_message)
        
        if not target_plan:
            return self._format_response(
                "请告诉我您想要升级到哪个套餐：\n\n"
                "• 基础版 - ¥99/月\n"
                "• 专业版 - ¥199/月\n"
                "• 企业版 - ¥399/月\n\n"
                "我来帮您处理套餐升级。"
            )
        
        # 处理套餐升级
        upgrade_result = await self._execute_tool(
            "upgrade_service_plan",
            user_id=state.user_id,
            target_plan=target_plan
        )
        
        if upgrade_result["success"]:
            upgrade_info = upgrade_result["result"]
            
            response_content = f"**套餐升级处理结果：**\n\n"
            response_content += f"• 原套餐：{upgrade_info['old_plan']}\n"
            response_content += f"• 新套餐：{upgrade_info['new_plan']}\n"
            response_content += f"• 升级费用：¥{upgrade_info['upgrade_cost']}\n"
            response_content += f"• 生效时间：{upgrade_info['effective_date']}\n"
            response_content += f"• 下次账单日期：{upgrade_info['next_billing_date']}\n\n"
            
            response_content += "套餐升级已成功处理！新功能将在生效时间后可用。\n"
            response_content += "如有任何问题，请随时联系我们。"
            
            return self._format_response(
                response_content,
                confidence=0.95,
                metadata={"upgrade_info": upgrade_info}
            )
        else:
            return self._format_response(
                "抱歉，套餐升级处理失败。可能的原因：\n"
                "• 账户余额不足\n"
                "• 目标套餐不存在\n"
                "• 当前套餐不支持升级\n\n"
                "建议您先检查账户余额或联系人工客服。"
            )
    
    async def _handle_account_balance(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理账户余额查询"""
        balance_result = await self._execute_tool(
            "check_account_balance",
            user_id=state.user_id
        )
        
        if balance_result["success"]:
            balance_info = balance_result["result"]
            
            response_content = f"**账户余额信息：**\n\n"
            response_content += f"• 当前余额：¥{balance_info['current_balance']}\n"
            response_content += f"• 可用余额：¥{balance_info['available_balance']}\n"
            response_content += f"• 冻结金额：¥{balance_info['frozen_amount']}\n"
            response_content += f"• 上次更新：{balance_info['last_updated']}\n\n"
            
            if balance_info["current_balance"] < 100:
                response_content += "⚠️ 您的账户余额较低，建议及时充值以免影响服务使用。"
            
            return self._format_response(
                response_content,
                confidence=0.95,
                metadata={"balance_info": balance_info}
            )
        else:
            return self._format_response("抱歉，无法获取账户余额信息，请稍后再试或联系人工客服。")
    
    async def _handle_billing_history(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理账单历史查询"""
        # 提取查询时间范围
        days = self._extract_time_range(user_message)
        
        billing_result = await self._execute_tool(
            "get_billing_history",
            user_id=state.user_id,
            days=days
        )
        
        if billing_result["success"]:
            billing_info = billing_result["result"]
            
            response_content = f"**账单历史记录（最近{days}天）：**\n\n"
            
            if billing_info["transactions"]:
                for transaction in billing_info["transactions"]:
                    response_content += f"• {transaction['date']} - {transaction['description']} - ¥{transaction['amount']}\n"
                
                response_content += f"\n**统计信息：**\n"
                response_content += f"• 总交易笔数：{billing_info['total_transactions']}\n"
                response_content += f"• 总消费金额：¥{billing_info['total_amount']}\n"
            else:
                response_content += "在指定时间范围内没有找到交易记录。"
            
            return self._format_response(
                response_content,
                confidence=0.9,
                metadata={"billing_info": billing_info}
            )
        else:
            return self._format_response("抱歉，无法获取账单历史记录，请稍后再试或联系人工客服。")
    
    async def _handle_service_ticket(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理服务工单创建"""
        # 提取工单类型和描述
        ticket_type = self._extract_ticket_type(user_message)
        
        ticket_result = await self._execute_tool(
            "create_service_ticket",
            user_id=state.user_id,
            ticket_type=ticket_type,
            description=user_message,
            priority="medium"
        )
        
        if ticket_result["success"]:
            ticket_info = ticket_result["result"]
            
            response_content = f"**服务工单创建成功：**\n\n"
            response_content += f"• 工单号：{ticket_info['ticket_id']}\n"
            response_content += f"• 工单类型：{ticket_info['ticket_type']}\n"
            response_content += f"• 优先级：{ticket_info['priority']}\n"
            response_content += f"• 创建时间：{ticket_info['created_at']}\n"
            response_content += f"• 预计处理时间：{ticket_info['estimated_resolution']}\n\n"
            response_content += "我们会尽快处理您的问题，并通过邮件或短信通知您处理结果。"
            
            return self._format_response(
                response_content,
                confidence=0.9,
                metadata={"ticket_info": ticket_info}
            )
        else:
            return self._format_response("抱歉，工单创建失败，请稍后再试或直接联系人工客服。")
    
    async def _handle_general_business_inquiry(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理一般业务咨询"""
        return self._format_response(
            "我是业务客服专员，可以帮您处理以下业务问题：\n\n"
            "📋 **订单服务**\n"
            "• 订单查询和状态跟踪\n"
            "• 订单修改和取消\n\n"
            "💰 **退款服务**\n"
            "• 退款申请处理\n"
            "• 售后服务支持\n\n"
            "📈 **套餐服务**\n"
            "• 套餐升级和变更\n"
            "• 服务功能咨询\n\n"
            "💳 **账户服务**\n"
            "• 账户余额查询\n"
            "• 账单历史记录\n\n"
            "🎫 **工单服务**\n"
            "• 问题反馈和投诉\n"
            "• 服务建议提交\n\n"
            "请告诉我您需要什么帮助？"
        )
    
    def _extract_order_id(self, message: str) -> Optional[str]:
        """从消息中提取订单号"""
        import re
        # 匹配订单号格式：ORD + 数字，或纯数字
        patterns = [
            r'ORD\d+',
            r'订单号[：:]?\s*([A-Z0-9]+)',
            r'单号[：:]?\s*([A-Z0-9]+)',
            r'\b([A-Z]{2,3}\d{6,})\b'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        
        return None
    
    def _extract_refund_reason(self, message: str) -> Optional[str]:
        """从消息中提取退款原因"""
        reason_keywords = {
            "质量问题": ["质量", "坏了", "损坏", "有问题"],
            "不满意": ["不满意", "不喜欢", "不合适"],
            "重复下单": ["重复", "多买了", "买错了"],
            "其他原因": ["其他", "别的原因"]
        }
        
        message_lower = message.lower()
        for reason, keywords in reason_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                return reason
        
        return None
    
    def _extract_target_plan(self, message: str) -> Optional[str]:
        """从消息中提取目标套餐"""
        plan_keywords = {
            "basic": ["基础", "基础版", "basic"],
            "professional": ["专业", "专业版", "professional", "pro"],
            "enterprise": ["企业", "企业版", "enterprise"]
        }
        
        message_lower = message.lower()
        for plan, keywords in plan_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                return plan
        
        return None
    
    def _extract_time_range(self, message: str) -> int:
        """从消息中提取时间范围（天数）"""
        import re
        
        # 匹配数字+天/月
        day_match = re.search(r'(\d+)\s*天', message)
        if day_match:
            return int(day_match.group(1))
        
        month_match = re.search(r'(\d+)\s*[个月]', message)
        if month_match:
            return int(month_match.group(1)) * 30
        
        # 默认返回30天
        return 30
    
    def _extract_ticket_type(self, message: str) -> str:
        """从消息中提取工单类型"""
        message_lower = message.lower()
        
        if any(keyword in message_lower for keyword in ["投诉", "不满", "差评"]):
            return "complaint"
        elif any(keyword in message_lower for keyword in ["建议", "意见", "改进"]):
            return "suggestion"
        elif any(keyword in message_lower for keyword in ["故障", "问题", "错误"]):
            return "technical_issue"
        else:
            return "general_inquiry"