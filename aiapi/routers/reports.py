from fastapi import APIRouter, Depends, Header, HTTPException, BackgroundTasks
from sqlmodel import Session
from aiapi.database import get_session, engine
from sqlmodel import Session as DBSession
from aiapi.models import Job
from aiapi.schemas import JobRead
from aiapi.security import get_current_role, require_roles
from aiapi.services import create_report_job, run_report_job

router = APIRouter(tags=["background jobs"])

@router.post("/reports", response_model=JobRead)
def start_report(background_tasks: BackgroundTasks,
                 idempotency_key: str = Header(..., alias="Idempotency-Key"),
                 session: Session = Depends(get_session),
                 role: str = Depends(require_roles("editor", "admin"))):
    if len(idempotency_key) < 8 or len(idempotency_key) > 128:
        raise HTTPException(400, detail={"code":"invalid_idempotency_key","message":"Idempotency-Key must be 8-128 characters."})
    job, created = create_report_job(session, idempotency_key)
    if created:
        background_tasks.add_task(_generate, job.id)
    return job

def _generate(job_id: int):
    with DBSession(engine) as session:
        run_report_job(session, job_id)

@router.get("/jobs/{job_id}", response_model=JobRead)
def job_status(job_id: int, session: Session = Depends(get_session),
               role: str = Depends(get_current_role)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(404, detail={"code":"job_not_found","message":"Job not found."})
    return job

@router.post("/admin/cleanup")
def cleanup(session: Session = Depends(get_session),
            role: str = Depends(require_roles("admin"))):
    jobs = session.query(Job).filter(Job.status.in_(["completed", "failed"])).all()
    count = len(jobs)
    for job in jobs:
        session.delete(job)
    session.commit()
    return {"deleted_jobs": count}
