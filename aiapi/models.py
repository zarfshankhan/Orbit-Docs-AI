from datetime import datetime, timezone
from typing import Optional
from sqlmodel import SQLModel, Field

def utcnow():
    return datetime.now(timezone.utc)

class Question(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    question: str
    answer: str
    source_document_id: Optional[int] = None
    user_role: str = "reader"
    created_at: datetime = Field(default_factory=utcnow)

class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    original_filename: str
    stored_filename: str = Field(index=True, unique=True)
    content_type: str
    size_bytes: int
    extracted_text: str = ""
    uploaded_by_role: str = "editor"
    created_at: datetime = Field(default_factory=utcnow)

class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    job_type: str = "report"
    status: str = "queued"
    idempotency_key: str = Field(index=True, unique=True)
    result_path: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
