from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session, select
from aiapi.database import get_session
from aiapi.models import Question
from aiapi.schemas import QuestionCreate, QuestionRead
from aiapi.security import get_current_role, require_roles
from aiapi.services import answer_question
from aiapi.providers import AIProviderError

router = APIRouter(prefix="/questions", tags=["questions"])

@router.post("", response_model=QuestionRead)
async def ask(payload: QuestionCreate, session: Session = Depends(get_session),
              role: str = Depends(get_current_role)):
    try:
        return await answer_question(session, payload.question, payload.document_id, role)
    except LookupError as exc:
        raise HTTPException(404, detail={"code":"document_not_found","message":str(exc)})
    except AIProviderError:
        raise HTTPException(503, detail={"code":"provider_unavailable","message":"AI provider is temporarily unavailable."})

@router.get("", response_model=list[QuestionRead])
def history(session: Session = Depends(get_session), role: str = Depends(get_current_role)):
    return session.exec(select(Question).order_by(Question.created_at.desc()).limit(100)).all()

@router.get("/{question_id}", response_model=QuestionRead)
def get_question(question_id: int, session: Session = Depends(get_session), role: str = Depends(get_current_role)):
    item = session.get(Question, question_id)
    if not item:
        raise HTTPException(404, detail={"code":"not_found","message":"Question not found."})
    return item

@router.delete("/{question_id}")
def delete_question(question_id: int, session: Session = Depends(get_session),
                    role: str = Depends(require_roles("editor", "admin"))):
    item = session.get(Question, question_id)
    if not item:
        raise HTTPException(404, detail={"code":"not_found","message":"Question not found."})
    session.delete(item)
    session.commit()
    return {"deleted": True, "id": question_id}
