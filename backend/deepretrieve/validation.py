"""Admission checks for local PDF files before publishing a registration."""

from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import DependencyError, FileNotDecryptedError, PyPdfError


class PDFValidationError(ValueError):
    """The supplied document cannot be admitted to the library."""


def validate_size(size: int, limit: int) -> None:
    if size == 0:
        raise PDFValidationError("Cannot register an empty PDF")
    if size > limit:
        raise PDFValidationError(f"PDF exceeds the limit of {limit} bytes")


def validate_pdf(path: Path, max_pages: int) -> int:
    """Inspect the staged bytes and page tree without rendering or extracting text."""
    with path.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise PDFValidationError("Missing PDF signature")
        stream.seek(0)
        try:
            reader = PdfReader(stream, strict=True)
            if reader.is_encrypted:
                raise PDFValidationError("Encrypted PDFs are unsupported")
            declared = reader.root_object["/Pages"]["/Count"]
            if declared > max_pages:
                raise PDFValidationError(f"PDF exceeds the limit of {max_pages} pages")
            count = len(reader.pages)
            if count > max_pages:
                raise PDFValidationError(f"PDF exceeds the limit of {max_pages} pages")
            if not count:
                raise PDFValidationError("PDF contains no pages")
            if count != declared:
                raise PDFValidationError("Inconsistent PDF page count")
            for page in reader.pages:
                if page.get("/Type") != "/Page" or "/MediaBox" not in page:
                    raise PDFValidationError("Invalid PDF page structure")
            return count
        except PDFValidationError:
            raise
        except (DependencyError, FileNotDecryptedError) as exc:
            raise PDFValidationError("Encrypted PDFs are unsupported") from exc
        except (PyPdfError, ValueError, TypeError, KeyError, IndexError,
                AttributeError, RecursionError, OverflowError) as exc:
            raise PDFValidationError("Malformed or unreadable PDF") from exc
