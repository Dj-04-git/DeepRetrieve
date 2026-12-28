"""Register local PDFs independently of any search index."""

from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .config import load_settings
from .duplicates import TEXT_KEY, text_fingerprint
from .metadata import MetadataStore
from .models import Document
from .validation import PDFValidationError, validate_pdf, validate_size


def register_document(source: Path, *, domain: str = "scientific") -> Document:
    """Store one PDF and return its original registration on repeated imports."""
    return register_with_result(source, domain=domain)[0]


def register_with_result(
    source: Path, *, domain: str = "scientific", uploaded_name: str | None = None
) -> tuple[Document, bool]:
    """Return the stored record and whether this import created it."""
    source = Path(source)
    if source.suffix.lower() != ".pdf":
        raise PDFValidationError("Expected a PDF file")
    if not source.is_file():
        raise FileNotFoundError(source)

    settings = load_settings()
    catalog = MetadataStore(settings.data_dir)
    validate_size(source.stat().st_size, settings.max_pdf_bytes)
    root = settings.data_dir / "documents"
    root.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem so the final rename publishes both files.
    with TemporaryDirectory(dir=root, prefix=".pending-") as temporary:
        staging = Path(temporary)
        original = staging / "original.pdf"
        digest = sha256()
        with source.open("rb") as reader, original.open("xb") as writer:
            while block := reader.read(1024 * 1024):
                validate_size(writer.tell() + len(block), settings.max_pdf_bytes)
                digest.update(block)
                writer.write(block)

        size = original.stat().st_size
        validate_size(size, settings.max_pdf_bytes)
        page_count = validate_pdf(original, settings.max_pdf_pages)
        checksum = digest.hexdigest()
        destination = root / checksum
        if destination.exists():
            return catalog.register(_existing(destination, checksum, size)), False

        document = Document(
            filename=uploaded_name or source.name,
            file_type="pdf",
            file_size=size,
            checksum=checksum,
            storage_path=destination / original.name,
            source="browser" if uploaded_name else str(source.resolve()),
            domain=domain,
            metadata={"page_count": page_count, TEXT_KEY: text_fingerprint(original)},
        )
        (staging / "document.json").write_text(
            document.model_dump_json(indent=2), encoding="utf-8"
        )
        try:
            staging.rename(destination)
        except OSError:
            # Another import may have published the same content first.
            if not destination.is_dir():
                raise
            return catalog.register(_existing(destination, checksum, size)), False
        # Publish files first. A retry or library read repairs a missed DB insert.
        return catalog.register(document), True


def _existing(folder: Path, checksum: str, size: int) -> Document:
    existing = Document.model_validate_json((folder / "document.json").read_bytes())
    if (
        existing.checksum != checksum
        or existing.storage_path != folder / "original.pdf"
        or existing.file_size != size
        or existing.file_type != "pdf"
    ):
        raise ValueError("Stored registration does not match the imported PDF")
    with existing.storage_path.open("rb") as stored:
        if file_digest(stored, "sha256").hexdigest() != checksum:
            raise ValueError("Stored PDF checksum mismatch")
    return existing
