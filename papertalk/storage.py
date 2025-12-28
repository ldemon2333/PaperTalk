"""Local storage helpers wrapping hello-agents NoteTool."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from hello_agents.tools import NoteTool

from .models import PaperRecord


class PaperLibrary:
    """Manages library metadata using NoteTool plus a lightweight index."""

    def __init__(self, notes_workspace: Path, index_path: Path):
        self._notes_workspace = Path(notes_workspace)
        self._index_path = Path(index_path)
        self._note_tool = NoteTool(workspace=str(self._notes_workspace))
        self._records: Dict[str, PaperRecord] = {}
        self._load()

    # ------------------------------------------------------------------
    # Basic persistence helpers
    # ------------------------------------------------------------------
    def _load(self) -> None:
        if self._index_path.exists():
            with open(self._index_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            records = (PaperRecord.from_dict(item) for item in data)
            self._records = {record.paper_id: record for record in records}
        else:
            self._records = {}

    def _persist(self) -> None:
        payload = [record.to_dict() for record in self._records.values()]
        self._index_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._index_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------
    # NoteTool integration
    # ------------------------------------------------------------------
    @staticmethod
    def _extract_note_id(response: str) -> Optional[str]:
        match = re.search(r"ID:\s*(note_[0-9_]+)", response)
        return match.group(1) if match else None

    def _create_note(self, record: PaperRecord, summary: str) -> Optional[str]:
        metadata_table = summary
        content = (
            f"## Paper Metadata\n\n"
            f"- Paper ID: {record.paper_id}\n"
            f"- Title: {record.title}\n"
            f"- Stored Path: {record.stored_path}\n"
            f"- Uploaded At: {record.uploaded_at}\n\n"
            f"## Notes\n\n{metadata_table}"
        )
        note_response = self._note_tool.run({
            "action": "create",
            "title": record.title,
            "content": content,
            "note_type": "reference",
            "tags": ["paper", record.paper_id]
        })
        return self._extract_note_id(note_response)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def ensure_unique_id(self, candidate: str) -> str:
        slug = candidate
        counter = 1
        while slug in self._records:
            slug = f"{candidate}-{counter}"
            counter += 1
        return slug

    def register(self, record: PaperRecord, summary: str) -> PaperRecord:
        note_id = self._create_note(record, summary)
        if note_id:
            record.note_id = note_id
        self._records[record.paper_id] = record
        self._persist()
        return record

    def list_papers(self) -> List[PaperRecord]:
        return sorted(self._records.values(), key=lambda r: r.uploaded_at)

    def find_by_title(self, title: str) -> Optional[PaperRecord]:
        normalized = title.strip().lower()
        for record in self._records.values():
            if record.title.lower() == normalized:
                return record
        return None

    def find(self, identifier: str) -> Optional[PaperRecord]:
        if identifier in self._records:
            return self._records[identifier]
        return self.find_by_title(identifier)

    def remove(self, paper_id: str, delete_note: bool = True) -> bool:
        record = self._records.pop(paper_id, None)
        if not record:
            return False
        self._persist()
        if delete_note and record.note_id:
            self._note_tool.run({"action": "delete", "note_id": record.note_id})
        return True

    def contains(self, paper_id: str) -> bool:
        return paper_id in self._records

    def as_rows(self) -> Iterable[Dict[str, str]]:
        for record in self.list_papers():
            yield {
                "paper_id": record.paper_id,
                "title": record.title,
                "filename": record.filename,
                "uploaded_at": record.uploaded_at,
            }

    def size(self) -> int:
        return len(self._records)
