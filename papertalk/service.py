"""High level orchestration for paper ingestion and querying."""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .config import SETTINGS
from .models import PaperRecord
from .pdf_utils import build_metadata_block, copy_into_library, derive_title, slugify
from .rag import PaperRAGManager
from .storage import PaperLibrary


class PaperService:
    """Coordinates ingestion, storage, and retrieval workflows."""

    def __init__(self, library: Optional[PaperLibrary] = None, rag_manager: Optional[PaperRAGManager] = None):
        self.library = library or PaperLibrary(
            notes_workspace=SETTINGS.notes_dir,
            index_path=SETTINGS.data_dir / "papers_index.json",
        )
        self.rag_manager = rag_manager or PaperRAGManager()

    # ------------------------------------------------------------------
    # Ingestion
    # ------------------------------------------------------------------
    def ingest_paper(self, file_path: str) -> PaperRecord:
        source = Path(file_path).expanduser().resolve()
        if not source.exists():
            raise FileNotFoundError(f"Unable to locate file: {file_path}")

        inferred_title = derive_title(source)
        paper_id = self.library.ensure_unique_id(slugify(inferred_title))
        stored_path = copy_into_library(source, SETTINGS.papers_dir, paper_id)

        ingestion_results = self.rag_manager.ingest_document(
            stored_path,
            namespaces=[paper_id, self.rag_manager.global_namespace],
        )

        uploaded_at = datetime.utcnow().isoformat()
        record = PaperRecord(
            paper_id=paper_id,
            title=inferred_title,
            source_path=str(source),
            stored_path=str(stored_path),
            uploaded_at=uploaded_at,
            metadata={
                "ingestion": [asdict(result) for result in ingestion_results],
            },
        )

        summary_table = build_metadata_block({
            "Paper ID": paper_id,
            "Title": inferred_title,
            "Stored File": stored_path.name,
            "Uploaded At": uploaded_at,
            "Global Namespace": self.rag_manager.global_namespace,
            "Chunk Counts": ", ".join(
                f"{result.namespace}:{result.chunk_count or '?'}" for result in ingestion_results
            ),
        })

        self.library.register(record, summary_table)
        return record

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def list_papers(self) -> List[PaperRecord]:
        return self.library.list_papers()

    def describe_library(self) -> str:
        rows = list(self.library.as_rows())
        if not rows:
            return "📭 当前知识库为空，先上传一篇论文吧。"
        lines = [
            "| Paper ID | Title | Filename | Uploaded At |",
            "| --- | --- | --- | --- |",
        ]
        for row in rows:
            lines.append(
                f"| {row['paper_id']} | {row['title']} | {row['filename']} | {row['uploaded_at']} |"
            )
        return "\n".join(lines)

    def query_specific_paper(self, question: str, paper_identifier: str) -> str:
        if not question.strip():
            raise ValueError("Question cannot be empty.")
        record = self.library.find(paper_identifier)
        if not record:
            raise ValueError(f"未找到论文: {paper_identifier}")
        response = self.rag_manager.ask(question, namespace=record.paper_id)
        prefix = f"🎯 基于《{record.title}》的回答:\n\n"
        return prefix + response

    def query_library(self, question: str) -> str:
        if not question.strip():
            raise ValueError("Question cannot be empty.")
        response = self.rag_manager.ask(question)
        return "🌐 知识库回答:\n\n" + response

    # ------------------------------------------------------------------
    # Maintenance
    # ------------------------------------------------------------------
    def remove_paper(self, paper_identifier: str) -> bool:
        record = self.library.find(paper_identifier)
        if not record:
            return False
        # Clear dedicated namespace and delete metadata
        self.rag_manager.clear_namespace(record.paper_id)
        self.library.remove(record.paper_id)
        stored_path = Path(record.stored_path)
        if stored_path.exists():
            stored_path.unlink()
        return True
