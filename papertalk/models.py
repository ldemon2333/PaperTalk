"""Data models for PaperTalk."""

from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class PaperRecord:
    """Represents a single ingested paper in the local library."""

    paper_id: str
    title: str
    source_path: str
    stored_path: str
    uploaded_at: str
    note_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def filename(self) -> str:
        return Path(self.stored_path).name

    @property
    def uploaded_datetime(self) -> datetime:
        return datetime.fromisoformat(self.uploaded_at)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        return data

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "PaperRecord":
        payload = dict(payload)
        payload.setdefault("metadata", {})
        return cls(**payload)
