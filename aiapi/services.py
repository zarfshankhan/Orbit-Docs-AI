import os, re, uuid
from pathlib import Path
from sqlmodel import Session, select
from aiapi.config import get_settings
from aiapi.models import Document, Job, Question, utcnow
from aiapi.providers import AIProvider, AIProviderError

settings = get_settings()
provider = AIProvider()
ALLOWED_TYPES = {
    ".txt": {"text/plain"},
    ".pdf": {"application/pdf"},
    ".docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
}

def safe_filename(filename: str) -> str:
    base = Path(filename or "upload").name
    base = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return base[:100] or "upload"

def extract_text(path: Path, suffix: str) -> str:
    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".pdf":
        try:
            import fitz
            doc = fitz.open(path)
            return "\n".join(page.get_text() for page in doc)[:50000]
        except ImportError:
            return "[PDF stored. Install pymupdf to enable PDF text extraction.]"
    if suffix == ".docx":
        try:
            from docx import Document as DocxDocument
            return "\n".join(p.text for p in DocxDocument(path).paragraphs)[:50000]
        except ImportError:
            return "[DOCX stored. Install python-docx to enable DOCX text extraction.]"
    return ""

async def save_upload(session: Session, filename: str, content_type: str, data: bytes, role: str):
    suffix = Path(filename or "").suffix.lower()
    if suffix not in ALLOWED_TYPES or content_type not in ALLOWED_TYPES[suffix]:
        raise ValueError("Unsupported file type. Upload TXT, PDF or DOCX.")
    if not data:
        raise ValueError("Uploaded file is empty.")
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise ValueError(f"File exceeds {settings.max_upload_mb} MB limit.")
    os.makedirs(settings.upload_dir, exist_ok=True)
    stored = f"{uuid.uuid4().hex}{suffix}"
    path = Path(settings.upload_dir) / stored
    path.write_bytes(data)
    text = extract_text(path, suffix)
    doc = Document(original_filename=safe_filename(filename), stored_filename=stored,
                   content_type=content_type, size_bytes=len(data),
                   extracted_text=text, uploaded_by_role=role)
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc

async def answer_question(session: Session, question: str, document_id: int | None, role: str):
    context = ""
    if document_id is not None:
        doc = session.get(Document, document_id)
        if not doc:
            raise LookupError("Document not found.")
        context = doc.extracted_text
    else:
        docs = session.exec(select(Document).order_by(Document.created_at.desc()).limit(5)).all()
        context = "\n\n".join(d.extracted_text for d in docs if d.extracted_text)
    try:
        answer = await provider.answer(question, context)
    except AIProviderError:
        raise
    record = Question(question=question, answer=answer, source_document_id=document_id, user_role=role)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record

def create_report_job(session: Session, key: str):
    existing = session.exec(select(Job).where(Job.idempotency_key == key)).first()
    if existing:
        return existing, False
    job = Job(idempotency_key=key, status="queued")
    session.add(job)
    session.commit()
    session.refresh(job)
    return job, True

def run_report_job(session: Session, job_id: int):
    job = session.get(Job, job_id)
    if not job or job.status == "completed":
        return job
    job.status = "running"
    job.updated_at = utcnow()
    session.add(job)
    session.commit()
    try:
        os.makedirs(settings.report_dir, exist_ok=True)
        from sqlmodel import select
        docs = session.exec(select(Document)).all()
        questions = session.exec(select(Question)).all()
        report_path = Path(settings.report_dir) / f"report_{job_id}.txt"
        report_path.write_text(
            f"Orbit Docs AI Report\nDocuments: {len(docs)}\nQuestions: {len(questions)}\n",
            encoding="utf-8"
        )
        job.status = "completed"
        job.result_path = str(report_path)
    except Exception:
        job.status = "failed"
        job.error = "Report generation failed."
    job.updated_at = utcnow()
    session.add(job)
    session.commit()
    session.refresh(job)
    return job
