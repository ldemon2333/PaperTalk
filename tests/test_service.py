from pathlib import Path

import papertalk.service as service_module
from papertalk.config import PaperTalkSettings
from papertalk.rag import IngestionResult
from papertalk.service import PaperService


class FakeLibrary:
    def __init__(self):
        self.registered_record = None
        self.summary = None

    def ensure_unique_id(self, candidate: str) -> str:
        self.last_candidate = candidate
        return candidate

    def register(self, record, summary):
        self.registered_record = record
        self.summary = summary
        return record


class FakeRagManager:
    def __init__(self, namespace: str):
        self.global_namespace = namespace
        self.ingest_calls = []

    def ingest_document(self, stored_path: Path, namespaces):
        self.ingest_calls.append((Path(stored_path), tuple(namespaces)))
        return [
            IngestionResult(namespace=ns, message="ok", chunk_count=42)
            for ns in namespaces
        ]


def test_ingest_paper_registers_metadata(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    settings = PaperTalkSettings(
        data_dir=data_dir,
        papers_dir=data_dir / "papers",
        notes_dir=data_dir / "notes",
        vector_dir=data_dir / "vector",
        global_namespace="global-ns",
        vector_collection="test-collection",
        chunk_size=256,
        chunk_overlap=32,
    )
    for folder in (settings.papers_dir, settings.notes_dir, settings.vector_dir):
        folder.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(service_module, "SETTINGS", settings)

    fake_library = FakeLibrary()
    fake_rag = FakeRagManager(namespace=settings.global_namespace)
    service = PaperService(library=fake_library, rag_manager=fake_rag)

    source_pdf = tmp_path / "attention.pdf"
    source_pdf.write_text("dummy", encoding="utf-8")

    record = service.ingest_paper(str(source_pdf))

    assert record.paper_id == "attention"
    assert fake_library.registered_record is record
    assert fake_library.summary.startswith("| 属性 | 值 |")

    assert len(record.metadata["ingestion"]) == 2
    assert all(item["chunk_count"] == 42 for item in record.metadata["ingestion"])

    stored_path, namespaces = fake_rag.ingest_calls[0]
    assert stored_path.parent == settings.papers_dir
    assert namespaces == (record.paper_id, settings.global_namespace)

    copied_file = settings.papers_dir / f"{record.paper_id}.pdf"
    assert copied_file.exists()
