"""Command-line interface for PaperTalk."""

from __future__ import annotations

import argparse
import textwrap
from typing import Optional

from .agent import build_research_assistant
from .service import PaperService


class PaperTalkCLI:
    """Thin CLI wrapper so the project is usable without a UI."""

    def __init__(self, service: Optional[PaperService] = None):
        self.service = service or PaperService()

    def build_parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="PaperTalk - Paper-centric RAG assistant")
        sub = parser.add_subparsers(dest="command")

        ingest = sub.add_parser("ingest", help="上传并索引论文")
        ingest.add_argument("file", help="PDF 文件路径")

        sub.add_parser("list", help="查看已存论文")

        ask = sub.add_parser("ask", help="跨论文问答")
        ask.add_argument("question", help="提问内容")
        ask.add_argument("--paper", help="指定论文标题或 ID", dest="paper")

        sub.add_parser("agent", help="启动交互式 Agent 会话")

        return parser

    def run(self, argv: Optional[list[str]] = None) -> str:
        parser = self.build_parser()
        args = parser.parse_args(argv)

        if args.command == "ingest":
            record = self.service.ingest_paper(args.file)
            return textwrap.dedent(
                f"""
                ✅ 已入库: {record.title}
                - Paper ID: {record.paper_id}
                - 文件: {record.filename}
                - 上传时间: {record.uploaded_at}
                """.strip()
            )

        if args.command == "list":
            return self.service.describe_library()

        if args.command == "ask":
            if args.paper:
                return self.service.query_specific_paper(args.question, args.paper)
            return self.service.query_library(args.question)

        if args.command == "agent":
            agent = build_research_assistant(self.service)
            print("💬 输入 exit 退出。\n")
            while True:
                try:
                    user = input("你: ").strip()
                except (KeyboardInterrupt, EOFError):
                    print("\n👋 再见！")
                    break
                if not user or user.lower() in {"exit", "quit"}:
                    print("👋 再见！")
                    break
                response = agent.run(user)
                print(f"助手: {response}\n")
            return ""

        parser.print_help()
        return ""
