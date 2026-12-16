# Orbit Docs AI — Production-Style AI Backend API

A production-style AI backend project built with **FastAPI, SQLModel, SQLite, JWT Authentication, and Streamlit**.

Orbit Docs AI allows users to upload documents, ask AI-powered questions, retrieve saved question history, manage records, and generate background reports.

## 1. Project Features

- FastAPI REST API with versioned endpoints.
- Modular architecture using routers and service layers.
- SQLModel and SQLite database integration.
- API-key authentication.
- JWT-based authentication and role management.
- Three user roles: Reader, Editor, and Admin.
- Document upload and validation.
- AI-powered question answering with document context.
- Question history and record management.
- Background report generation.
- Idempotency support for report requests.
- API rate limiting.
- Request IDs and standardized error responses.
- Server-Sent Events (SSE) streaming endpoint.
- Pytest test suite.
- Streamlit frontend connected to the FastAPI backend.
- Interactive API documentation through Swagger UI.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11+ | Programming language |
| FastAPI | Backend API |
| SQLModel | Database models and ORM |
| SQLite | Database |
| Pydantic | Data validation |
| JWT | User authentication |
| Streamlit | Frontend interface |
| Requests | Frontend API communication |
| Pytest | Automated testing |
| OpenAI API | AI-powered responses |

## 3. Project Structure

```text
Orbit-Docs-AI/
│
├── aiapi/
│   ├── routers/
│   │   ├── auth.py
│   │   ├── questions.py
│   │   ├── documents.py
│   │   ├── reports.py
│   │   ├── jobs.py
│   │   └── admin.py
│   │
│   ├── config.py
│   ├── database.py
│   ├── errors.py
│   ├── main.py
│   ├── models.py
│   ├── providers.py
│   ├── schemas.py
│   ├── security.py
│   └── services.py
│
├── frontend/
│   └── streamlit_app.py
│
├── tests/
│
├── storage/
│
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
├── smoke_test.py
└── README.md
```

*Note: The listed router filenames and folders should match the actual files in your repository.*

## 4. Installation and Setup

### Step 1: Clone the Repository

```powershell
git clone YOUR-GITHUB-REPOSITORY-URL
cd Orbit-Docs-AI
```

### Step 2: Create Virtual Environment

```powershell
py -3.11 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For PDF and DOCX document extraction, install the optional packages if they are not already included:

```powershell
pip install pymupdf python-docx
```

### Step 4: Configure Environment Variables

Create your local `.env` file:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your own configuration.

Example:

```env
APP_NAME=Orbit Docs AI API
API_V1_PREFIX=/v1
DATABASE_URL=sqlite:///./orbit_docs.db

JWT_SECRET=REPLACE_WITH_A_LONG_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_MINUTES=30

API_KEYS=dev-api-key:admin,reader-key:reader,editor-key:editor

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

AI_TIMEOUT_SECONDS=15
AI_MAX_RETRIES=2

UPLOAD_DIR=./storage/uploads
MAX_UPLOAD_MB=5
RATE_LIMIT_PER_MINUTE=30
REPORT_DIR=./storage/reports
```

**Security:** Never upload `.env` or real API keys to GitHub. Use your own secure JWT secret and API keys. The example keys are only for local development.

## 5. Run the FastAPI Backend

Start the backend:

```powershell
uvicorn aiapi.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

Alternative API documentation:

http://127.0.0.1:8000/redoc

## 6. Authentication and Authorization

The project uses API-key authentication to obtain JWT access tokens.

### Available Roles

| Role | Permissions |
|---|---|
| Reader | Read records and ask questions |
| Editor | Reader permissions plus document uploads and permitted record deletion |
| Admin | Administrative operations and cleanup |

### Generate an Access Token

PowerShell example:

```powershell
$body = @{api_key="dev-api-key"} | ConvertTo-Json

$tokenResponse = Invoke-RestMethod `
    -Method Post `
    -Uri http://127.0.0.1:8000/v1/auth/token `
    -ContentType "application/json" `
    -Body $body

$token = $tokenResponse.access_token

$headers = @{
    Authorization = "Bearer $token"
}
```

Use the API key configured in your `.env` file.

## 7. Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/ready` | Readiness check |
| POST | `/v1/auth/token` | Generate JWT token |
| POST | `/v1/questions` | Ask a question |
| GET | `/v1/questions` | Retrieve question history |
| GET | `/v1/questions/{id}` | Retrieve a question |
| DELETE | `/v1/questions/{id}` | Delete a question |
| POST | `/v1/documents` | Upload a document |
| GET | `/v1/documents` | List documents |
| POST | `/v1/reports` | Generate a report |
| GET | `/v1/jobs/{id}` | Check job status |
| POST | `/v1/admin/cleanup` | Administrative cleanup |
| POST | `/v1/ask/stream` | Stream AI responses |

Report generation requires an `Idempotency-Key` header.

## 8. Example API Requests

### Ask a Question

```powershell
$payload = @{
    question = "What does the uploaded document say?"
} | ConvertTo-Json

Invoke-RestMethod `
    -Method Post `
    -Uri http://127.0.0.1:8000/v1/questions `
    -Headers $headers `
    -ContentType "application/json" `
    -Body $payload
```

### Upload a Document

```powershell
curl.exe -X POST "http://127.0.0.1:8000/v1/documents" `
    -H "Authorization: Bearer $token" `
    -F "file=@sample.txt"
```

### Generate a Report

```powershell
Invoke-RestMethod `
    -Method Post `
    -Uri http://127.0.0.1:8000/v1/reports `
    -Headers (@{
        Authorization = "Bearer $token"
        "Idempotency-Key" = "report-run-0001"
    })
```

## 9. Run the Streamlit Frontend

Orbit Docs AI includes a Streamlit frontend that communicates with the FastAPI backend.

### Terminal 1: Start Backend

```powershell
uvicorn aiapi.main:app --reload
```

### Terminal 2: Start Frontend

```powershell
streamlit run frontend/streamlit_app.py
```

Open the frontend in your browser:

http://localhost:8501

Enter your configured API key in the sidebar and authenticate.

### Frontend Features

- Dashboard
- Backend connection status
- User authentication
- Role information
- Ask AI questions
- Upload documents
- View uploaded documents
- Question history
- Generate reports
- Check background job status
- Admin dashboard

The Streamlit frontend sends requests to FastAPI. Backend authentication, authorization, validation, and rate limiting remain enforced by the API.

## 10. Run Automated Tests

Run the test suite:

```powershell
pytest -v
```

The included tests should be checked for coverage of:

- Health and readiness endpoints.
- API-key and JWT authentication.
- Role-based access control.
- Question creation and persistence.
- Document validation.
- Report idempotency.
- Background job lookup.
- Streaming responses.

Add further tests for AI provider timeouts, retries, and rate limiting before production deployment.

## 11. Security and Production Considerations

- Keep `.env` and all secret keys out of GitHub.
- Replace development API keys and JWT secrets.
- Use Redis for distributed rate limiting in multi-worker deployments.
- Use a durable task queue such as Celery or RQ for production background jobs.
- Apply upload validation, malware scanning, and file retention policies.
- Protect uploaded documents and generated reports.
- Test AI responses against a verified document-based test set.
- The local fallback AI response is intended for development and testing, not as a replacement for a real AI provider.

## 12. Screenshots for Assignment Submission

Capture the following screenshots for the Module 8 assignment:

1. Swagger UI showing available API endpoints.
2. Successful API authentication.
3. Successful document upload.
4. Successful AI question response.
5. Report generation and job status.
6. Streamlit frontend dashboard.
7. Successful `pytest -v` output.
8. GitHub repository showing the project files.

Add the screenshots to your final assignment ZIP.

## 13. Important Notes

- Python 3.11 or later is recommended.
- Configure `.env` before running the application.
- Start the FastAPI backend before starting Streamlit.
- Use the same API key in the frontend that is configured in the backend.
- Optional PDF/DOCX dependencies may be needed depending on enabled document formats.
- Verify the actual endpoint schemas and test results against your implementation before submission.

---

**Project:** Orbit Docs AI  
**Backend:** FastAPI  
**Frontend:** Streamlit  
**Database:** SQLite / SQLModel

## 14. Detail
**Name:** Zarfshan Attiq Khan
**Github link:** 