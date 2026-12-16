from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlmodel import Session, select
from aiapi.database import get_session
from aiapi.models import Document
from aiapi.schemas import DocumentRead
from aiapi.security import get_current_role, require_roles
from aiapi.services import save_upload

router = APIRouter(prefix="/documents", tags=["documents"])

@router.post("", response_model=DocumentRead)
async def upload(file: UploadFile = File(...), session: Session = Depends(get_session),
                 role: str = Depends(require_roles("editor", "admin"))):
    data = await file.read()
    try:
        return await save_upload(session, file.filename or "upload", file.content_type or "",
                                 data, role)
    except ValueError as exc:
        raise HTTPException(400, detail={"code":"invalid_upload","message":str(exc)})

@router.get("", response_model=list[DocumentRead])
def list_documents(session: Session = Depends(get_session), role: str = Depends(get_current_role)):
    return session.exec(select(Document).order_by(Document.created_at.desc()).limit(100)).all()
