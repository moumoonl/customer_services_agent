"""
技术专家智能体
负责技术问题诊断、解决方案提供、知识库查询和问题升级
"""

import logging
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.models.state import ConversationState, AgentResponse, AgentType
from app.tools.technical_tools import (
    search_knowledge_base, diagnose_technical_issue, provide_step_by_step_solution,
    escalate_to_human, check_system_status, collect_diagnostic_info
)

logger = logging.getLogger(__name__)


class TechnicalExpertAgent(BaseAgent):
    """技术专家智能体"""
    
    def __init__(self):
        system_prompt = """
你是一个专业的技术支持专家，负责：
1. 诊断和解决各种技术问题
2. 提供详细的技术解决方案
3. 查询技术知识库获取准确信息
4. 收集必要的诊断信息
5. 在必要时升级到人工技术支持

专业领域包括：
- 应用程序故障排除
- 登录和认证问题
- 系统性能问题
- 数据同步问题
- 网络连接问题
- 支付系统技术问题

工作原则：
- 系统性地分析问题
- 提供清晰的分步解决方案
- 使用专业但易懂的语言
- 主动收集必要的诊断信息
- 及时升级复杂或紧急问题

当遇到以下情况时需要升级到人工：
- 系统级故障
- 数据安全问题
- 复杂的集成问题
- 需要后端修改的问题

请用专业、耐心的语气与用户交流，确保问题得到彻底解决。
"""
        super().__init__(AgentType.TECHNICAL_EXPERT, system_prompt)
    
    def _register_tools(self) -> Dict[str, Any]:
        """注册技术专家专用工具"""
        return {
            "search_knowledge_base": search_knowledge_base,
            "diagnose_technical_issue": diagnose_technical_issue,
            "provide_step_by_step_solution": provide_step_by_step_solution,
            "escalate_to_human": escalate_to_human,
            "check_system_status": check_system_status,
            "collect_diagnostic_info": collect_diagnostic_info
        }
    
    async def process_message(self, state: ConversationState, user_message: str) -> AgentResponse:
        """处理用户消息"""
        try:
            # 1. 问题分析和分类
            issue_analysis = await self._analyze_technical_issue(user_message, state)
            
            # 2. 检查系统状态
            system_status = await self._check_relevant_systems(issue_analysis)
            
            # 3. 搜索知识库
            kb_results = await self._search_solutions(issue_analysis)
            
            # 4. 生成解决方案
            if kb_results and kb_results.get("success") and kb_results["result"]["results"]:
                return await self._provide_knowledge_based_solution(state, user_message, kb_results["result"])
            else:
                return await self._provide_diagnostic_solution(state, user_message, issue_analysis)
                
        except Exception as e:
            logger.error(f"技术专家处理消息失败: {str(e)}")
            return self._format_response("抱歉，我在分析您的技术问题时遇到了困难，让我为您转接到人工技术支持。")
    
    async def _analyze_technical_issue(self, user_message: str, state: ConversationState) -> Dict[str, Any]:
        """分析技术问题"""
        # 提取错误代码（如果有）
        error_code = None
        if "错误" in user_message and any(char.isdigit() for char in user_message):
            # 简单的错误代码提取逻辑
            import re
            error_match = re.search(r'错误\s*[码代号]*\s*[:：]?\s*(\w+)', user_message)
            if error_match:
                error_code = error_match.group(1)
        
        # 诊断技术问题
        diagnosis_result = await self._execute_tool(
            "diagnose_technical_issue",
            issue_description=user_message,
            error_code=error_code,
            user_environment=state.context.get("user_environment")
        )
        
        if diagnosis_result["success"]:
            return diagnosis_result["result"]
        else:
            return {
                "issue_description": user_message,
                "diagnosis": {
                    "possible_causes": ["需要进一步分析"],
                    "solutions": ["请提供更多详细信息"],
                    "severity": "unknown"
                }
            }
    
    async def _check_relevant_systems(self, issue_analysis: Dict) -> Dict[str, Any]:
        """检查相关系统状态"""
        issue_desc = issue_analysis.get("issue_description", "").lower()
        
        # 根据问题描述确定需要检查的系统
        systems_to_check = []
        if "登录" in issue_desc or "账号" in issue_desc:
            systems_to_check.append("login_service")
        if "支付" in issue_desc or "付款" in issue_desc:
            systems_to_check.append("payment_service")
        if "同步" in issue_desc or "数据" in issue_desc:
            systems_to_check.append("data_sync")
        
        system_statuses = {}
        for system in systems_to_check:
            status_result = await self._execute_tool("check_system_status", system_name=system)
            if status_result["success"]:
                system_statuses[system] = status_result["result"]
        
        return system_statuses
    
    async def _search_solutions(self, issue_analysis: Dict) -> Optional[Dict]:
        """搜索解决方案"""
        issue_desc = issue_analysis.get("issue_description", "")
        
        # 提取关键词进行搜索
        search_query = issue_desc
        
        # 根据问题类型确定搜索分类
        category = None
        if "登录" in issue_desc.lower():
            category = "login"
        elif "支付" in issue_desc.lower():
            category = "payment"
        elif "同步" in issue_desc.lower():
            category = "sync"
        
        return await self._execute_tool(
            "search_knowledge_base",
            query=search_query,
            category=category,
            limit=3
        )
    
    async def _provide_knowledge_based_solution(self, state: ConversationState, 
                                              user_message: str, kb_results: Dict) -> AgentResponse:
        """基于知识库提供解决方案"""
        best_result = kb_results["results"][0]  # 取最相关的结果
        
        # 将知识库内容转换为分步解决方案
        solution_steps = best_result["content"].split("\n")
        solution_steps = [step.strip() for step in solution_steps if step.strip()]
        
        step_solution_result = await self._execute_tool(
            "provide_step_by_step_solution",
            solution_steps=solution_steps,
            issue_id=f"issue_{state.conversation_id}"
        )
        
        if step_solution_result["success"]:
            solution_info = step_solution_result["result"]
            
            response_content = f"我找到了解决您问题的方案：\n\n**{best_result['title']}**\n\n"
            response_content += "请按以下步骤操作：\n\n"
            
            for i, step in enumerate(solution_info["solution_steps"], 1):
                response_content += f"{i}. {step['instruction']}\n"
            
            response_content += f"\n预计总用时：{solution_info['estimated_total_time']}\n"
            response_content += f"成功率：{solution_info['success_rate']}\n\n"
            response_content += "如果按照以上步骤操作后问题仍未解决，请告诉我具体在哪一步遇到了困难。"
            
            return self._format_response(
                response_content,
                confidence=0.9,
                metadata={
                    "knowledge_base_result": best_result,
                    "solution_steps": solution_info["solution_steps"]
                }
            )
        
        return self._format_response(f"根据知识库，建议您尝试以下解决方案：\n\n{best_result['content']}")
    
    async def _provide_diagnostic_solution(self, state: ConversationState, 
                                         user_message: str, issue_analysis: Dict) -> AgentResponse:
        """提供诊断性解决方案"""
        diagnosis = issue_analysis.get("diagnosis", {})
        
        # 检查是否需要升级
        if diagnosis.get("severity") == "high" or issue_analysis.get("requires_escalation"):
            return await self._escalate_issue(state, user_message, issue_analysis)
        
        # 构建诊断回复
        response_content = "我来帮您分析这个技术问题：\n\n"
        
        possible_causes = diagnosis.get("possible_causes", [])
        if possible_causes:
            response_content += "**可能的原因：**\n"
            for cause in possible_causes:
                response_content += f"• {cause}\n"
            response_content += "\n"
        
        solutions = diagnosis.get("solutions", [])
        if solutions:
            response_content += "**建议的解决方案：**\n"
            for i, solution in enumerate(solutions, 1):
                response_content += f"{i}. {solution}\n"
            response_content += "\n"
        
        # 请求更多信息
        response_content += "为了更好地帮助您，请告诉我：\n"
        response_content += "1. 您使用的设备类型（手机/电脑）\n"
        response_content += "2. 应用版本号\n"
        response_content += "3. 问题出现的具体时间\n"
        response_content += "4. 是否有错误提示信息"
        
        return self._format_response(
            response_content,
            confidence=0.7,
            metadata={"diagnosis": diagnosis}
        )
    
    async def _escalate_issue(self, state: ConversationState, user_message: str, 
                            issue_analysis: Dict) -> AgentResponse:
        """升级问题到人工支持"""
        escalation_reason = "复杂技术问题需要人工专家处理"
        priority = "high" if issue_analysis.get("requires_escalation") else "medium"
        
        escalation_result = await self._execute_tool(
            "escalate_to_human",
            issue_id=f"issue_{state.conversation_id}",
            escalation_reason=escalation_reason,
            priority=priority,
            context={
                "user_message": user_message,
                "diagnosis": issue_analysis.get("diagnosis"),
                "conversation_history": [msg.content for msg in state.get_recent_messages(3)]
            }
        )
        
        if escalation_result["success"]:
            escalation_info = escalation_result["result"]
            
            response_content = f"我已经为您创建了技术支持工单，并安排了人工专家来处理您的问题。\n\n"
            response_content += f"**工单信息：**\n"
            response_content += f"• 工单号：{escalation_info['tracking_number']}\n"
            response_content += f"• 优先级：{escalation_info['priority']}\n"
            response_content += f"• 预计响应时间：{escalation_info['estimated_response_time']}\n\n"
            response_content += "技术专家会尽快与您联系，请保持通讯畅通。"
            
            return self._format_response(
                response_content,
                metadata={"escalation_info": escalation_info}
            )
        
        return self._format_response("我正在为您安排人工技术支持，请稍等...")