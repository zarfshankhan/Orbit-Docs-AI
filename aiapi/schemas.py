from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field

Role = Literal["reader", "editor", "admin"]

class TokenRequest(BaseModel):
    api_key: str = Field(min_length=8)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Role

class QuestionCreate(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    document_id: Optional[int] = None

class QuestionRead(BaseModel):
    id: int
    question: str
    answer: str
    source_document_id: Optional[int]
    user_role: str
    created_at: datetime

class DocumentRead(BaseModel):
    id: int
    original_filename: str
    content_type: str
    size_bytes: int
    created_at: datetime

class JobRead(BaseModel):
    id: int
    job_type: str
    status: str
    error: Optional[str]
    created_at: datetime
    updated_at: datetime

class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str
