"""Register local PDFs independently of any search index."""

from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .config import load_settings
from .models import Document


def register_document(source: Path, *, domain: str = "scientific") -> Document:
    """Store one PDF and return its original registration on repeated imports."""
    source = Path(source)
    if source.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF file")
    if not source.is_file():
        raise FileNotFoundError(source)

    root = load_settings().data_dir / "documents"
    root.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem so the final rename publishes both files.
    with TemporaryDirectory(dir=root, prefix=".pending-") as temporary:
        staging = Path(temporary)
        original = staging / "original.pdf"
        digest = sha256()
        with source.open("rb") as reader, original.open("xb") as writer:
            while block := reader.read(1024 * 1024):
                digest.update(block)
                writer.write(block)

        size = original.stat().st_size
        if not size:
            raise ValueError("Cannot register an empty PDF")

        checksum = digest.hexdigest()
        destination = root / checksum
        document = Document(
            filename=source.name,
            file_type="pdf",
            file_size=size,
            checksum=checksum,
            storage_path=destination / original.name,
            source=str(source.resolve()),
            domain=domain,
        )
        (staging / "document.json").write_text(
            document.model_dump_json(indent=2), encoding="utf-8"
        )
        try:
            staging.rename(destination)
        except OSError:
            # Another import may have published the same content first.
            record = destination / "document.json"
            if not record.is_file():
                raise
            existing = Document.model_validate_json(record.read_bytes())
            if (
                existing.checksum != checksum
                or existing.storage_path != document.storage_path
                or existing.file_size != size
                or existing.file_type != document.file_type
            ):
                raise ValueError("Stored registration does not match the imported PDF")
            with existing.storage_path.open("rb") as stored:
                if file_digest(stored, "sha256").hexdigest() != checksum:
                    raise ValueError("Stored PDF checksum mismatch")
            return existing
        return document
