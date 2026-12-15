import os
import logging
from pathlib import Path

import requests
import streamlit as st
from server.core.config import settings

API_BASE_URL = (
    os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
    + "/api"
)
CATEGORIES_ENDPOINT = f"{API_BASE_URL}/categories/"
DOCUMENTS_ENDPOINT = f"{API_BASE_URL}/documents/"

REQUEST_TIMEOUT = 60
MAX_UPLOAD_SIZE_MB = 10
ALLOWED_EXTENSIONS = {".pdf", ".txt"}

VALID_REVIEW_STATUSES = {"pending", "approved", "rejected"}
VALID_PROCESSING_STATUSES = {"pending", "processing", "completed", "failed"}

logger = logging.getLogger(__name__)


def get_categories() -> list[dict]:
    try:
        response = requests.get(
            CATEGORIES_ENDPOINT,
            timeout=15,
        )
        response.raise_for_status()

        categories = response.json()

        if not isinstance(categories, list):
            raise ValueError("Invalid category response.")

        return [
            category
            for category in categories
            if isinstance(category, dict)
            and isinstance(category.get("id"), int)
            and isinstance(category.get("name"), str)
        ]

    except requests.exceptions.RequestException as error:
        logger.exception("Unable to retrieve document categories.")
        raise RuntimeError(
            "Unable to load document categories. Please try again."
        ) from error

    except ValueError as error:
        logger.exception("Invalid category data received.")
        raise RuntimeError(
            "The server returned invalid category information."
        ) from error


def validate_upload(
    title: str,
    uploaded_file,
    category_id: int | None,
) -> str | None:

    if not title or len(title.strip()) < 2:
        return "Document title must contain at least two characters."

    if category_id is None:
        return "Please select a document category."

    if uploaded_file is None:
        return "Please select a document to upload."

    filename = Path(uploaded_file.name).name

    if not filename:
        return "Invalid filename."

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return "Only PDF and TXT files are supported."

    contents = uploaded_file.getvalue()

    if not contents:
        return "The selected file is empty."

    max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if len(contents) > max_size:
        return f"File size must not exceed {MAX_UPLOAD_SIZE_MB} MB."

    if extension == ".pdf" and not contents.startswith(b"%PDF-"):
        return "The selected file is not a valid PDF."

    if extension == ".txt":
        try:
            contents.decode("utf-8-sig")
        except UnicodeDecodeError:
            return "Text files must use UTF-8 encoding."

    return None


def upload_document(
    title: str,
    category_id: int,
    uploaded_file,
    admin_token: str,
) -> dict:

    if not admin_token:
        raise RuntimeError(
            "Administrator authentication is required."
        )

    headers = {
        "Authorization": f"Bearer {admin_token}",
    }

    data = {
        "title": title.strip(),
        "category_id": str(category_id),
    }

    extension = Path(uploaded_file.name).suffix.lower()

    files = {
        "file": (
            Path(uploaded_file.name).name,
            uploaded_file.getvalue(),
            "application/pdf"
            if extension == ".pdf"
            else "text/plain",
        )
    }

    try:
        response = requests.post(
            DOCUMENTS_ENDPOINT,
            headers=headers,
            data=data,
            files=files,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Invalid upload response.")

        required_fields = {
            "id",
            "title",
            "review_status",
            "processing_status",
        }

        if not required_fields.issubset(result):
            raise ValueError(
                "Upload response is missing required fields."
            )

        if not isinstance(result["id"], int):
            raise ValueError("Invalid document ID in upload response.")

        if not isinstance(result["title"], str):
            raise ValueError("Invalid document title in upload response.")

        if result["review_status"] not in VALID_REVIEW_STATUSES:
            raise ValueError("Invalid review status in upload response.")

        if result["processing_status"] not in VALID_PROCESSING_STATUSES:
            raise ValueError("Invalid processing status in upload response.")

        return result

    except requests.exceptions.Timeout as error:
        logger.warning("Document upload request timed out.")
        raise RuntimeError(
            "The upload request timed out. Check the document "
            "status before attempting another upload."
        ) from error

    except requests.exceptions.ConnectionError as error:
        logger.warning("Document upload service is unavailable.")
        raise RuntimeError(
            "Unable to connect to the document service."
        ) from error

    except requests.exceptions.HTTPError as error:
        status_code = error.response.status_code

        if status_code == 401:
            message = (
                "Your administrator session has expired. "
                "Please log in again."
            )
        elif status_code == 403:
            message = "You do not have permission to upload documents."
        elif status_code == 413:
            message = "The uploaded document exceeds the permitted size."
        elif status_code == 422:
            message = "The document information is invalid."
        else:
            message = "The server could not process your upload."

        logger.warning(
            "Document upload failed with HTTP status %s.",
            status_code,
        )

        raise RuntimeError(message) from error

    except ValueError as error:
        logger.exception("Invalid upload response received.")
        raise RuntimeError(
            "The server returned an invalid upload response."
        ) from error


def render_upload_form() -> None:

    admin_token = st.session_state.get("admin_token")

    if not admin_token:
        st.warning(
            "Please log in as an administrator before uploading documents."
        )
        return

    st.subheader("Upload Knowledge Document")

    st.write(
        "Add official club documents to the Knowledge Hub."
    )

    try:
        categories = get_categories()

    except RuntimeError as error:
        st.error(str(error))
        return

    if not categories:
        st.info(
            "No active document categories are available. "
            "Please configure categories before uploading."
        )
        return

    category_options = {
        category["name"]: category["id"]
        for category in categories
    }

    with st.form(
        "document_upload_form",
        clear_on_submit=False,
    ):

        title = st.text_input(
            "Document title",
            max_chars=255,
            placeholder="Enter a descriptive document title",
        )

        category_name = st.selectbox(
            "Document category",
            options=list(category_options.keys()),
        )

        uploaded_file = st.file_uploader(
            "Select document",
            type=["pdf", "txt"],
            help="Maximum file size: 10 MB.",
        )

        submitted = st.form_submit_button(
            "Upload Document",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    category_id = category_options[category_name]

    validation_error = validate_upload(
        title=title,
        uploaded_file=uploaded_file,
        category_id=category_id,
    )

    if validation_error:
        st.error(validation_error)
        return

    with st.spinner("Uploading and processing document..."):

        try:
            result = upload_document(
                title=title,
                category_id=category_id,
                uploaded_file=uploaded_file,
                admin_token=admin_token,
            )

        except RuntimeError as error:
            st.error(str(error))
            return

    st.success("Document uploaded successfully.")

    st.markdown(f"**Document:** {result['title']}")
    st.markdown(f"**Document ID:** {result['id']}")

    review_status = result["review_status"]
    processing_status = result["processing_status"]

    st.markdown(f"**Review status:** {review_status.title()}")

    if review_status == "pending":
        st.info(
            "This document is awaiting administrator review. "
            "It is not available to students until approved."
        )
    elif review_status == "approved":
        st.success("This document has been approved.")
    else:
        st.warning("This document has been rejected.")

    st.markdown(
        f"**Processing status:** {processing_status.title()}"
    )

    if processing_status == "completed":
        st.success("Document successfully processed and indexed.")

    elif processing_status == "failed":
        st.error(
            "The document was uploaded, but processing failed. "
            "You can retry processing from the Admin Dashboard."
        )

    elif processing_status == "processing":
        st.info("Document processing is still in progress.")

    else:
        st.info("Document processing is pending.")
