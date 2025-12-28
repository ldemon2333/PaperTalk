"""Factory for the ResearchAssistant agent."""

from __future__ import annotations

from hello_agents import HelloAgentsLLM, SimpleAgent, ToolRegistry

from .service import PaperService
from .tools import (
    ListPapersTool,
    QueryKnowledgeBaseTool,
    QuerySpecificPaperTool,
    UploadPaperTool,
)

SYSTEM_PROMPT = """你是 ResearchAssistant —— 一名资深科研助理。\n\n工作要点：\n1. 优先理解用户意图，必要时调用工具完成任务。\n2. 当涉及论文入库、检索或问题回答时，请结合可用工具，自主探索最优步骤。\n3. 回答需结构清晰、引用充分，必要时注明信息来源。\n4. 如果工具返回错误或数据为空，需在回答中说明并提供下一步建议。"""


def build_research_assistant(service: PaperService | None = None) -> SimpleAgent:
    service = service or PaperService()
    registry = ToolRegistry()
    registry.register_tool(UploadPaperTool(service))
    registry.register_tool(ListPapersTool(service))
    registry.register_tool(QuerySpecificPaperTool(service))
    registry.register_tool(QueryKnowledgeBaseTool(service))

    agent = SimpleAgent(
        name="ResearchAssistant",
        llm=HelloAgentsLLM(),
        system_prompt=SYSTEM_PROMPT,
        tool_registry=registry,
        enable_tool_calling=True,
    )
    return agent
