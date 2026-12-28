"""A registered document revision, independent of storage and domain."""

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import (
    AwareDatetime, BaseModel, ConfigDict, Field, JsonValue, StringConstraints,
)


class DocumentStatus(StrEnum):
    REGISTERED = "registered"
    PROCESSING = "processing"
    FAILED = "failed"
    READY = "ready"
    DELETION_PENDING = "deletion_pending"
    DELETED = "deleted"


NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Document(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    document_id: UUID = Field(default_factory=uuid4, frozen=True)
    version: int = Field(default=1, gt=0, strict=True, frozen=True)
    filename: NonEmpty
    file_type: NonEmpty
    file_size: int = Field(gt=0, strict=True)
    checksum: str = Field(pattern=r"^[0-9a-fA-F]{64}$")
    storage_path: Path
    source: NonEmpty
    domain: NonEmpty
    status: DocumentStatus = DocumentStatus.REGISTERED
    metadata: dict[str, JsonValue] = Field(default_factory=dict)
    access_metadata: dict[str, JsonValue] = Field(default_factory=dict)
    parser_version: NonEmpty | None = None
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC), frozen=True)
    updated_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    error_message: NonEmpty | None = None

    @property
    def is_ready(self) -> bool:
        return self.status == DocumentStatus.READY

    def set_status(self, status: DocumentStatus, *, error: str | None = None) -> None:
        """Record processing progress and clear previous errors on retry."""
        validated_status = DocumentStatus(status)
        self.error_message = error
        self.status = validated_status
        self.updated_at = datetime.now(UTC)
