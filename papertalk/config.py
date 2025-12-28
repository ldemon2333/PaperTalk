"""Central configuration for PaperTalk paths and defaults."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = (BASE_DIR / "data").resolve()
PAPERS_DIR = DATA_DIR / "papers"
NOTES_DIR = DATA_DIR / "notes"
VECTOR_DIR = DATA_DIR / "vector_store"

# Ensure required directories exist
for _path in (DATA_DIR, PAPERS_DIR, NOTES_DIR, VECTOR_DIR):
    _path.mkdir(parents=True, exist_ok=True)

GLOBAL_NAMESPACE = "papertalk_library"
VECTOR_COLLECTION = "papertalk_vectors"
DEFAULT_CHUNK_SIZE = 900
DEFAULT_CHUNK_OVERLAP = 120


@dataclass(frozen=True)
class PaperTalkSettings:
    """Runtime settings exposed to the rest of the app."""

    data_dir: Path = DATA_DIR
    papers_dir: Path = PAPERS_DIR
    notes_dir: Path = NOTES_DIR
    vector_dir: Path = VECTOR_DIR
    global_namespace: str = GLOBAL_NAMESPACE
    vector_collection: str = VECTOR_COLLECTION
    chunk_size: int = DEFAULT_CHUNK_SIZE
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP


SETTINGS = PaperTalkSettings()
