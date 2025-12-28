"""Abstractions over hello-agents RAGTool for paper workflows."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from hello_agents.tools import RAGTool

from .config import SETTINGS


@dataclass
class IngestionResult:
    namespace: str
    message: str
    chunk_count: Optional[int] = None


class PaperRAGManager:
    """Wraps RAGTool with sane defaults for the PaperTalk project."""

    def __init__(self):
        self._tool = RAGTool(
            knowledge_base_path=str(SETTINGS.vector_dir),
            collection_name=SETTINGS.vector_collection,
            rag_namespace=SETTINGS.global_namespace,
        )
        self.global_namespace = SETTINGS.global_namespace

    def ingest_document(
        self,
        file_path: Path,
        namespaces: Optional[List[str]] = None,
        chunk_size: int = SETTINGS.chunk_size,
        chunk_overlap: int = SETTINGS.chunk_overlap,
    ) -> List[IngestionResult]:
        namespaces = namespaces or [self.global_namespace]
        responses: List[IngestionResult] = []
        for namespace in namespaces:
            response = self._tool.run({
                "action": "add_document",
                "file_path": str(file_path),
                "namespace": namespace,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
            })
            responses.append(IngestionResult(namespace=namespace, message=response, chunk_count=_parse_chunk_count(response)))
        return responses

    def ask(self, question: str, namespace: Optional[str] = None) -> str:
        target_namespace = namespace or self.global_namespace
        return self._tool.run({
            "action": "ask",
            "question": question,
            "namespace": target_namespace,
            "include_citations": True,
            "enable_advanced_search": True,
        })

    def search(self, query: str, namespace: Optional[str] = None) -> str:
        target_namespace = namespace or self.global_namespace
        return self._tool.run({
            "action": "search",
            "query": query,
            "namespace": target_namespace,
            "enable_advanced_search": True,
        })

    def clear_namespace(self, namespace: str) -> str:
        return self._tool.run({
            "action": "clear",
            "namespace": namespace,
        })


def _parse_chunk_count(message: str) -> Optional[int]:
    import re

    match = re.search(r"分块数量[:：]\s*(\d+)", message)
    if match:
        try:
            return int(match.group(1))
        except ValueError:
            return None
    return None
