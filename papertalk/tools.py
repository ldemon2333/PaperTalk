"""Custom hello-agents tools for PaperTalk."""

from __future__ import annotations

from typing import List

from hello_agents.tools.base import Tool, ToolParameter

from .service import PaperService


class BasePaperTool(Tool):
    def __init__(self, name: str, description: str, service: PaperService):
        super().__init__(name=name, description=description)
        self.service = service


class UploadPaperTool(BasePaperTool):
    def __init__(self, service: PaperService):
        super().__init__("tool_upload_paper", "上传并索引一篇新的论文", service)

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="file_path",
                type="string",
                description="本地 PDF 文件路径",
                required=True,
            )
        ]

    def run(self, parameters):
        file_path = parameters.get("file_path")
        if not file_path:
            return "❌ 需要提供 file_path 参数。"
        try:
            record = self.service.ingest_paper(file_path)
        except FileNotFoundError as exc:
            return f"❌ {exc}"
        except Exception as exc:
            return f"❌ 上传失败: {exc}"
        return (
            "✅ 论文入库成功\n"
            f"- Paper ID: {record.paper_id}\n"
            f"- Title: {record.title}\n"
            f"- Stored File: {record.filename}\n"
            f"- Uploaded At: {record.uploaded_at}\n"
        )


class ListPapersTool(BasePaperTool):
    def __init__(self, service: PaperService):
        super().__init__("tool_list_papers", "列出当前知识库中的论文", service)

    def get_parameters(self) -> List[ToolParameter]:
        return []

    def run(self, parameters):
        return self.service.describe_library()


class QuerySpecificPaperTool(BasePaperTool):
    def __init__(self, service: PaperService):
        super().__init__("tool_query_specific_paper", "针对指定论文进行问答", service)

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="query",
                type="string",
                description="提问内容",
                required=True,
            ),
            ToolParameter(
                name="paper_name",
                type="string",
                description="论文标题或 Paper ID",
                required=True,
            ),
        ]

    def run(self, parameters):
        question = parameters.get("query", "")
        paper_name = parameters.get("paper_name", "")
        if not question or not paper_name:
            return "❌ 需要 query 与 paper_name 参数。"
        try:
            return self.service.query_specific_paper(question, paper_name)
        except Exception as exc:
            return f"❌ 查询失败: {exc}"


class QueryKnowledgeBaseTool(BasePaperTool):
    def __init__(self, service: PaperService):
        super().__init__("tool_query_knowledge_base", "面向整个知识库的问答", service)

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="query",
                type="string",
                description="问题内容",
                required=True,
            )
        ]

    def run(self, parameters):
        question = parameters.get("query", "")
        if not question:
            return "❌ 需要 query 参数。"
        try:
            return self.service.query_library(question)
        except Exception as exc:
            return f"❌ 查询失败: {exc}"
