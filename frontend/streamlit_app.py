
import streamlit as st
import requests
import uuid

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Orbit Docs AI",
    page_icon="📚",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# ==========================================
# 2. SESSION STATE
# ==========================================

defaults = {
    "token": "",
    "role": "",
    "api_key": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 3. API FUNCTIONS
# ==========================================

def get_headers():

    return {
        "x-api-key": st.session_state.api_key,
        "Authorization": f"Bearer {st.session_state.token}"
    }


def api_request(method, endpoint, **kwargs):

    try:
        headers = get_headers()

        # Merge extra headers without duplication
        extra_headers = kwargs.pop("headers", {})
        headers.update(extra_headers)

        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            headers=headers,
            timeout=30,
            **kwargs
        )

        if response.status_code >= 400:
            st.error(f"API Error: {response.status_code}")
            st.code(response.text)
            return None

        if response.status_code == 204 or not response.content:
            return {}

        return response.json()

    except requests.RequestException as error:

        st.error(f"Connection Error: {error}")
        return None


# ==========================================
# 4. SIDEBAR AUTHENTICATION
# ==========================================

st.sidebar.title("📚 Orbit Docs AI")
st.sidebar.caption("AI Document Management System")

api_key = st.sidebar.text_input(
    "API Key",
    value="local-dev-api-key",
    type="password"
)

if st.sidebar.button(
    "Connect / Get JWT",
    use_container_width=True
):

    try:

        response = requests.post(
            f"{API_URL}/v1/auth/token",
            headers={
                "x-api-key": api_key.strip()
            },
            json={
                "api_key": api_key.strip()
            },
            timeout=20
        )

        if response.status_code == 200:

            data = response.json()

            st.session_state.token = data["access_token"]
            st.session_state.role = data.get("role", "reader")
            st.session_state.api_key = api_key.strip()

            st.sidebar.success("Connected successfully!")

        else:

            st.session_state.token = ""

            st.sidebar.error(
                f"Authentication failed: {response.status_code}"
            )

            st.sidebar.code(response.text)

    except requests.RequestException as error:

        st.sidebar.error(str(error))


# Logout

if st.session_state.token:

    st.sidebar.success("Backend Connected")

    st.sidebar.write(
        f"Authenticated Role: {st.session_state.role.upper()}"
    )

    if st.sidebar.button("Logout"):

        st.session_state.token = ""
        st.session_state.role = ""
        st.session_state.api_key = ""

        st.rerun()

else:

    st.sidebar.warning("Please connect to backend")


# ==========================================
# 5. MAIN APPLICATION
# ==========================================

st.title("📚 Orbit Docs AI")

st.caption(
    "AI-powered Document Question Answering System"
)

if not st.session_state.token:

    st.info(
        "Connect to your backend using the sidebar "
        "to access the application."
    )

    st.stop()


# ==========================================
# 6. NAVIGATION
# ==========================================

pages = [
    "Dashboard",
    "Ask AI",
    "Upload Documents",
    "View Documents",
    "Questions History",
    "Generate Reports",
    "Job Status",
    "Admin Dashboard"
]

selected_page = st.sidebar.radio(
    "Navigation",
    pages
)


# ==========================================
# 7. DASHBOARD
# ==========================================

if selected_page == "Dashboard":

    st.header("📊 Dashboard")

    documents = api_request(
        "GET",
        "/v1/documents"
    )

    questions = api_request(
        "GET",
        "/v1/questions"
    )

    doc_count = len(documents) if isinstance(documents, list) else 0

    question_count = len(questions) if isinstance(questions, list) else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Documents", doc_count)

    col2.metric("Total Questions", question_count)

    col3.metric(
        "User Role",
        st.session_state.role.upper()
    )

    st.divider()

    st.subheader("Welcome to Orbit Docs AI")

    st.write(
        "Upload your documents, ask questions, "
        "and generate AI-powered reports."
    )

    st.info(
        "Use the sidebar to navigate between application features."
    )


# ==========================================
# 8. ASK AI
# ==========================================

elif selected_page == "Ask AI":

    st.header("🤖 Ask AI")

    st.write(
        "Ask questions about your uploaded documents."
    )

    question = st.text_area(
        "Enter your question",
        placeholder="What is this document about?"
    )

    if st.button("Ask AI", type="primary"):

        if question.strip():

            result = api_request(
                "POST",
                "/v1/questions",
                json={
                    "question": question.strip()
                }
            )

            if result is not None:

                st.success("Question submitted successfully!")

                st.subheader("AI Response")

                if isinstance(result, dict):

                    answer = result.get("answer")

                    if answer is not None:
                        st.write(answer)
                    else:
                        st.json(result)

                else:
                    st.write(result)

        else:

            st.warning("Please enter a question.")


# ==========================================
# 9. UPLOAD DOCUMENTS
# ==========================================

elif selected_page == "Upload Documents":

    st.header("📤 Upload Documents")

    if st.session_state.role not in ["editor", "admin"]:

        st.warning(
            "Only Editor and Admin users can upload documents."
        )

        st.stop()

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["txt", "md", "csv"]
    )

    if uploaded_file:

        st.write("Selected file:", uploaded_file.name)

        if st.button("Upload Document", type="primary"):

            result = api_request(
                "POST",
                "/v1/documents",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream"
                    )
                }
            )

            if result is not None:

                st.success("Document uploaded successfully!")

                st.json(result)


# ==========================================
# 10. VIEW DOCUMENTS
# ==========================================

elif selected_page == "View Documents":

    st.header("📁 Uploaded Documents")

    if st.button("Refresh Documents"):

        st.rerun()

    result = api_request(
        "GET",
        "/v1/documents"
    )

    if isinstance(result, list):

        st.metric(
            "Total Documents",
            len(result)
        )

        if result:

            st.dataframe(
                result,
                use_container_width=True
            )

        else:

            st.info("No documents uploaded yet.")

    elif result is not None:

        st.json(result)


# ==========================================
# 11. QUESTIONS HISTORY
# ==========================================

elif selected_page == "Questions History":

    st.header("📚 Questions History")

    result = api_request(
        "GET",
        "/v1/questions"
    )

    if isinstance(result, list):

        if result:

            for item in result:

                question_id = item.get("id")

                with st.expander(
                    f"Question ID: {question_id or 'N/A'}"
                ):

                    st.json(item)

                    if question_id:

                        if st.button(
                            "Delete Question",
                            key=f"delete_{question_id}"
                        ):

                            deleted = api_request(
                                "DELETE",
                                f"/v1/questions/{question_id}"
                            )

                            if deleted is not None:

                                st.success("Question deleted!")

                                st.rerun()

        else:

            st.info("No questions found.")

    elif result is not None:

        st.json(result)


# ==========================================
# 12. GENERATE REPORTS
# ==========================================

elif selected_page == "Generate Reports":

    st.header("📊 Generate Reports")

    st.write(
        "Create a background report job."
    )

    st.info(
        "A unique Idempotency-Key is generated for each new report request."
    )

    if st.button(
        "Generate Report",
        type="primary"
    ):

        idempotency_key = str(uuid.uuid4())

        result = api_request(
            "POST",
            "/v1/reports",
            headers={
                "Idempotency-Key": idempotency_key
            },
            json={}
        )

        if result is not None:

            st.success("Report request submitted!")

            st.subheader("Report Job Details")

            st.json(result)

            job_id = result.get("job_id") or result.get("id")

            if job_id:

                st.session_state["last_job_id"] = str(job_id)

                st.write("Your Job ID:")

                st.code(str(job_id))

                st.info(
                    "Open Job Status from the sidebar to check progress."
                )


# ==========================================
# 13. JOB STATUS
# ==========================================

elif selected_page == "Job Status":

    st.header("⏳ Background Job Status")

    default_job_id = st.session_state.get(
        "last_job_id",
        ""
    )

    job_id = st.text_input(
        "Enter Job ID",
        value=default_job_id
    )

    if st.button("Check Job Status", type="primary"):

        if job_id.strip():

            result = api_request(
                "GET",
                f"/v1/jobs/{job_id.strip()}"
            )

            if result is not None:

                st.subheader("Job Details")

                st.json(result)

        else:

            st.warning("Please enter a Job ID.")


# ==========================================
# 14. ADMIN DASHBOARD
# ==========================================

elif selected_page == "Admin Dashboard":

    st.header("⚙️ Admin Dashboard")

    if st.session_state.role != "admin":

        st.error("Admin access required.")

        st.stop()

    st.success("Administrator access granted.")

    st.subheader("System Cleanup")

    st.write(
        "Run the cleanup operation on the backend."
    )

    if st.button(
        "Run Cleanup",
        type="primary"
    ):

        result = api_request(
            "POST",
            "/v1/admin/cleanup",
            json={}
        )

        if result is not None:

            st.success("Cleanup request completed!")

            st.json(result)


# ==========================================
# 15. FOOTER
# ==========================================

st.divider()

st.caption(
    "Orbit Docs AI | FastAPI + Streamlit "
)
