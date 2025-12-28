"""Utility helpers for working with PDF files and paper metadata."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Optional


def derive_title(file_path: Path) -> str:
    """Best-effort extraction of a paper title from PDF metadata."""

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    title: Optional[str] = None

    try:
        from pypdf import PdfReader  # Lazy import to keep startup light

        reader = PdfReader(str(path))
        meta_title = getattr(reader.metadata, "title", None) or getattr(reader.metadata, "/Title", None)
        if isinstance(meta_title, str) and meta_title.strip():
            title = meta_title.strip()
        elif reader.pages:
            text = reader.pages[0].extract_text() or ""
            for line in text.splitlines():
                cleaned = line.strip()
                if cleaned:
                    title = cleaned
                    break
    except Exception:
        # Swallow PDF parsing issues and fall back to filename-based title
        title = None

    if not title:
        title = path.stem

    return title[:200].strip()


def slugify(value: str, fallback: str = "paper") -> str:
    """Convert free-form titles into filesystem-friendly identifiers."""

    value = value.strip().lower()
    if not value:
        value = fallback
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return value or fallback


def copy_into_library(source: Path, destination_dir: Path, paper_id: str) -> Path:
    """Copy file into the managed papers directory."""

    destination_dir.mkdir(parents=True, exist_ok=True)
    suffix = source.suffix.lower() or ".pdf"
    destination = destination_dir / f"{paper_id}{suffix}"
    shutil.copy2(source, destination)
    return destination


def build_metadata_block(record_fields: dict) -> str:
    """Render a markdown metadata block for storing in NoteTool."""

    lines = ["| 属性 | 值 |", "| --- | --- |"]
    for key, value in record_fields.items():
        lines.append(f"| {key} | {value} |")
    return "\n".join(lines)
