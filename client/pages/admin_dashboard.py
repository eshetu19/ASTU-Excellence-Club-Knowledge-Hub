
import base64
import logging
import math
from pathlib import Path

import requests
import streamlit as st

from client.components.document_card import render_document_card
from client.components.upload_form import render_upload_form


logger = logging.getLogger(__name__)

API_BASE_URL = "http://127.0.0.1:8000/api"

LOGIN_ENDPOINT = f"{API_BASE_URL}/auth/login"
PROFILE_ENDPOINT = f"{API_BASE_URL}/auth/me"
DOCUMENTS_ENDPOINT = f"{API_BASE_URL}/documents/"
CATEGORIES_ENDPOINT = f"{API_BASE_URL}/categories/"

REQUEST_TIMEOUT = 30
FILE_REQUEST_TIMEOUT = 60
DOCUMENT_PAGE_SIZE = 10
MAX_UPLOAD_SIZE_MB = 10
ALLOWED_EXTENSIONS = {".pdf", ".txt"}

REJECTION_CATEGORIES = {
    "Confidential information": "confidential_info",
    "Inaccurate or outdated information": "inaccurate_or_outdated",
    "Not relevant to the Knowledge Hub": "not_relevant",
    "Incomplete or unreadable document": "incomplete_or_unreadable",
    "Other": "other",
}


# ---------------------------------------------------------
# GENERAL API HELPERS
# ---------------------------------------------------------

def get_auth_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
    }


def get_error_message(response: requests.Response | None) -> str:
    if response is None:
        return "The request could not be completed."

    try:
        data = response.json()

        if not isinstance(data, dict):
            return "The request could not be completed."

        detail = data.get("detail")

        if isinstance(detail, str):
            return detail

        error = data.get("error")

        if isinstance(error, dict):
            message = error.get("message")

            if isinstance(message, str):
                return message

        return "The request could not be completed."

    except (ValueError, AttributeError):
        return "The request could not be completed."


def handle_http_error(response: requests.Response) -> RuntimeError:
    status_code = response.status_code

    if status_code == 401:
        st.session_state.admin_token = None
        st.session_state.current_admin = None

        return RuntimeError(
            "Your administrator session has expired. "
            "Please sign in again."
        )

    if status_code == 403:
        return RuntimeError(
            "You do not have permission to perform this action."
        )

    return RuntimeError(get_error_message(response))


def handle_request_error(error: requests.exceptions.RequestException) -> RuntimeError:
    if isinstance(error, requests.exceptions.Timeout):
        return RuntimeError(
            "The request timed out. Refresh the document list "
            "before trying again."
        )

    if isinstance(error, requests.exceptions.ConnectionError):
        return RuntimeError(
            "Unable to connect to the backend. "
            "Please check whether the server is running."
        )

    if isinstance(error, requests.exceptions.HTTPError):
        response = error.response

        if response is not None:
            return handle_http_error(response)

    return RuntimeError(
        "The request could not be completed. Please try again."
    )


def api_request(
    method: str,
    endpoint: str,
    token: str,
    **kwargs,
) -> requests.Response:
    headers = kwargs.pop("headers", {})
    headers.update(get_auth_headers(token))

    try:
        response = requests.request(
            method=method,
            url=endpoint,
            headers=headers,
            timeout=kwargs.pop("timeout", REQUEST_TIMEOUT),
            **kwargs,
        )

        if response.status_code == 401:
            raise handle_http_error(response)

        response.raise_for_status()

        return response

    except RuntimeError:
        raise

    except requests.exceptions.RequestException as error:
        raise handle_request_error(error) from error


def get_json_response(response: requests.Response) -> dict:
    try:
        data = response.json()

    except ValueError as error:
        raise RuntimeError(
            "The server returned an invalid response."
        ) from error

    if not isinstance(data, dict):
        raise RuntimeError(
            "The server returned an invalid response."
        )

    return data


# ---------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------

def login_admin(email: str, password: str) -> bool:
    try:
        response = requests.post(
            LOGIN_ENDPOINT,
            json={
                "email": email,
                "password": password,
            },
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code != 200:
            st.error(get_error_message(response))
            return False

        data = get_json_response(response)
        access_token = data.get("access_token")

        if not isinstance(access_token, str) or not access_token:
            st.error("The server did not return an access token.")
            return False

        st.session_state.admin_token = access_token

        return True

    except requests.exceptions.RequestException:
        logger.exception("Administrator login request failed.")

        st.error(
            "Unable to connect to the backend. "
            "Please check whether the server is running."
        )

        return False

    except (ValueError, RuntimeError):
        logger.exception("Invalid login response.")
        st.error("The server returned an invalid login response.")
        return False


def get_admin_profile(token: str) -> dict | None:
    try:
        response = requests.get(
            PROFILE_ENDPOINT,
            headers=get_auth_headers(token),
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code in (401, 403):
            return None

        response.raise_for_status()

        profile = response.json()

        if not isinstance(profile, dict):
            raise ValueError("Invalid administrator profile.")

        return profile

    except requests.exceptions.RequestException:
        logger.exception("Unable to retrieve administrator profile.")
        st.error("Unable to load your administrator profile.")
        return {}

    except ValueError:
        logger.exception("Invalid administrator profile response.")
        st.error("The server returned an invalid profile response.")
        return {}


def render_login() -> None:
    st.title("Administrator Login")

    st.write(
        "Sign in to manage the ASTU Excellence Club "
        "Knowledge Hub."
    )

    with st.form("admin_login_form"):

        email = st.text_input(
            "Email address",
            placeholder="admin@example.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
        )

        submitted = st.form_submit_button(
            "Sign in",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    if not email.strip() or not password:
        st.warning("Please enter both your email and password.")
        return

    if login_admin(email.strip(), password):
        st.rerun()


def logout_admin() -> None:
    st.session_state.admin_token = None
    st.session_state.current_admin = None
    st.session_state.pop("document_page", None)

    st.rerun()


def render_admin_header(admin: dict) -> None:
    col1, col2 = st.columns([3, 1])

    with col1:
        st.title("Admin Dashboard")

        st.caption(
            f"Signed in as {admin.get('email', 'Administrator')}"
        )

    with col2:
        if st.button(
            "Log out",
            use_container_width=True,
        ):
            logout_admin()


# ---------------------------------------------------------
# CATEGORY MANAGEMENT
# ---------------------------------------------------------

def get_categories() -> list[dict]:
    try:
        response = requests.get(
            CATEGORIES_ENDPOINT,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        categories = response.json()

        if not isinstance(categories, list):
            raise ValueError("Invalid category response.")

        valid_categories = []

        for category in categories:

            if not isinstance(category, dict):
                continue

            category_id = category.get("id")
            category_name = category.get("name")

            if (
                isinstance(category_id, int)
                and not isinstance(category_id, bool)
                and isinstance(category_name, str)
                and category_name.strip()
            ):
                valid_categories.append(category)

        return valid_categories

    except requests.exceptions.RequestException as error:
        logger.exception("Unable to retrieve document categories.")

        raise RuntimeError(
            "Unable to load document categories."
        ) from error

    except ValueError as error:
        logger.exception("Invalid category response.")

        raise RuntimeError(
            "The server returned invalid category information."
        ) from error


# ---------------------------------------------------------
# UPLOAD SECTION
# ---------------------------------------------------------

def render_upload_section() -> None:
    st.subheader("Upload Knowledge Documents")

    st.write(
        "Add PDF or TXT documents to the Knowledge Hub. "
        "Uploaded documents are processed before they can "
        "be used by the public assistant."
    )

    render_upload_form()


# ---------------------------------------------------------
# DOCUMENT LISTING AND PAGINATION
# ---------------------------------------------------------

def get_document_page(token: str, page: int) -> dict:
    response = api_request(
        "GET",
        DOCUMENTS_ENDPOINT,
        token,
        params={
            "page": page,
            "page_size": DOCUMENT_PAGE_SIZE,
        },
    )

    data = get_json_response(response)

    required_fields = {
        "items",
        "total",
        "page",
        "page_size",
        "total_pages",
    }

    if not required_fields.issubset(data):
        raise ValueError("Document list response is incomplete.")

    documents = data["items"]

    if (
        not isinstance(documents, list)
        or any(not isinstance(item, dict) for item in documents)
    ):
        raise ValueError("Invalid document records.")

    if data["page"] != page:
        raise ValueError("Unexpected document page returned.")

    if (
        isinstance(data["total"], bool)
        or not isinstance(data["total"], int)
        or data["total"] < 0
    ):
        raise ValueError("Invalid document count.")

    if (
        isinstance(data["total_pages"], bool)
        or not isinstance(data["total_pages"], int)
        or data["total_pages"] < 0
    ):
        raise ValueError("Invalid pagination information.")

    for document in documents:

        document_id = document.get("id")

        if (
            isinstance(document_id, bool)
            or not isinstance(document_id, int)
            or document_id <= 0
        ):
            raise ValueError("Invalid document ID.")

    return data


def render_document_section(token: str) -> None:
    st.subheader("Manage Documents")

    try:
        first_page = get_document_page(token, 1)

        total = first_page["total"]
        total_pages = first_page["total_pages"]

        st.caption(f"{total} document(s) in the system")

        if total == 0:
            st.info("No documents have been uploaded yet.")
            st.session_state.document_page = 1
            return

        if "document_page" not in st.session_state:
            st.session_state.document_page = 1

        current_page = st.session_state.document_page

        if current_page > total_pages:
            current_page = max(total_pages, 1)
            st.session_state.document_page = current_page

        if total_pages > 1:

            selected_page = st.selectbox(
                "Document page",
                options=list(range(1, total_pages + 1)),
                index=current_page - 1,
                format_func=lambda page: (
                    f"Page {page} of {total_pages}"
                ),
                key="document_page_selector",
            )

            if selected_page != current_page:
                st.session_state.document_page = selected_page
                st.rerun()

        if current_page == 1:
            selected_data = first_page
        else:
            selected_data = get_document_page(
                token,
                current_page,
            )

        documents = selected_data["items"]

        if not documents:
            st.info("No documents are available on this page.")
            return

        for document in documents:
            render_document_management_item(
                document=document,
                token=token,
            )

    except RuntimeError as error:
        st.error(str(error))

        if not st.session_state.get("admin_token"):
            st.rerun()

    except requests.exceptions.RequestException:
        logger.exception("Unable to retrieve documents.")

        st.error(
            "Unable to load documents. "
            "Please check the backend connection."
        )

    except (ValueError, AttributeError):
        logger.exception("Invalid document list response.")
        st.error("The server returned an invalid document list.")


# ---------------------------------------------------------
# DOCUMENT ACTIONS
# ---------------------------------------------------------

def perform_document_action(
    document_id: int,
    action: str,
    token: str,
    payload: dict | None = None,
) -> dict | None:

    allowed_actions = {
        "process",
        "approve",
        "revoke-approval",
        "reject",
    }

    if action not in allowed_actions:
        raise ValueError("Unsupported document action.")

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}/{action}"

    response = api_request(
        "POST",
        endpoint,
        token,
        json=payload if payload is not None else {},
    )

    result = get_json_response(response)

    if result.get("id") != document_id:
        raise RuntimeError("The server returned an unexpected document.")

    return result


def update_document_metadata(
    document_id: int,
    title: str,
    category_id: int,
    token: str,
) -> dict:

    payload = {
        "title": title.strip(),
        "category_id": category_id,
    }

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}"

    response = api_request(
        "PATCH",
        endpoint,
        token,
        json=payload,
    )

    result = get_json_response(response)

    if result.get("id") != document_id:
        raise RuntimeError("The server returned an unexpected document.")

    return result


def delete_document(
    document_id: int,
    token: str,
) -> None:

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}"

    api_request(
        "DELETE",
        endpoint,
        token,
    )


def replace_document_file(
    document_id: int,
    uploaded_file,
    token: str,
) -> dict:

    if uploaded_file is None:
        raise RuntimeError("Please select a replacement file.")

    filename = Path(uploaded_file.name).name
    extension = Path(filename).suffix.lower()
    contents = uploaded_file.getvalue()

    if extension not in ALLOWED_EXTENSIONS:
        raise RuntimeError("Only PDF and TXT files are supported.")

    if not contents:
        raise RuntimeError("The selected file is empty.")

    max_size = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if len(contents) > max_size:
        raise RuntimeError(
            f"File size must not exceed {MAX_UPLOAD_SIZE_MB} MB."
        )

    if extension == ".pdf" and not contents.startswith(b"%PDF-"):
        raise RuntimeError("The selected file is not a valid PDF.")

    if extension == ".txt":
        try:
            contents.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise RuntimeError(
                "Text files must use UTF-8 encoding."
            ) from error

    mime_type = (
        "application/pdf"
        if extension == ".pdf"
        else "text/plain"
    )

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}/file"

    response = api_request(
        "PUT",
        endpoint,
        token,
        files={
            "file": (
                filename,
                contents,
                mime_type,
            )
        },
        timeout=FILE_REQUEST_TIMEOUT,
    )

    result = get_json_response(response)

    if result.get("id") != document_id:
        raise RuntimeError("The server returned an unexpected document.")

    return result


# ---------------------------------------------------------
# DOCUMENT PREVIEW AND DOWNLOAD
# ---------------------------------------------------------

def get_document_file(
    document_id: int,
    action: str,
    token: str,
) -> tuple[bytes, str]:

    if action not in {"preview", "download"}:
        raise ValueError("Unsupported file action.")

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}/{action}"

    response = api_request(
        "GET",
        endpoint,
        token,
        timeout=FILE_REQUEST_TIMEOUT,
    )

    contents = response.content

    if not contents:
        raise RuntimeError("The server returned an empty file.")

    content_type = response.headers.get(
        "Content-Type",
        "application/octet-stream",
    )

    return contents, content_type


def render_document_preview(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]
    file_type = str(document.get("file_type", "")).lower()
    filename = document.get("original_filename", "document")

    try:
        with st.spinner("Loading document preview..."):

            contents, content_type = get_document_file(
                document_id=document_id,
                action="preview",
                token=token,
            )

        if file_type == "pdf" or "application/pdf" in content_type:

            encoded_file = base64.b64encode(contents).decode("utf-8")

            pdf_html = f"""
                <iframe
                    src="data:application/pdf;base64,{encoded_file}"
                    width="100%"
                    height="650"
                    type="application/pdf"
                    style="border: 1px solid #ddd; border-radius: 8px;"
                ></iframe>
            """

            st.components.v1.html(
                pdf_html,
                height=670,
                scrolling=True,
            )

        elif file_type == "txt":

            try:
                text_content = contents.decode("utf-8-sig")

            except UnicodeDecodeError:
                st.error("The text file could not be decoded as UTF-8.")
                return

            st.text_area(
                "Document content",
                value=text_content,
                height=400,
                disabled=True,
                key=f"preview_text_{document_id}",
            )

        else:
            st.info(
                f"Preview is not available for this file type: "
                f"{file_type or 'unknown'}."
            )

        st.download_button(
            label="Download document",
            data=contents,
            file_name=filename,
            mime=content_type,
            key=f"download_document_{document_id}",
            use_container_width=True,
        )

    except RuntimeError as error:
        st.error(str(error))

    except requests.exceptions.RequestException:
        logger.exception(
            "Unable to retrieve document file %s.",
            document_id,
        )
        st.error("Unable to retrieve the document file.")


# ---------------------------------------------------------
# METADATA EDITING
# ---------------------------------------------------------

def render_metadata_editor(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]

    with st.expander("Edit document information"):

        try:
            categories = get_categories()

        except RuntimeError as error:
            st.error(str(error))
            return

        if not categories:
            st.warning("No active categories are available.")
            return

        category_names = {
            category["id"]: category["name"]
            for category in categories
        }

        category_ids = list(category_names.keys())

        current_category_id = document.get("category_id")

        if current_category_id not in category_ids:
            st.warning(
                "The document's current category is no longer active. "
                "Select an active category before saving."
            )
            default_index = 0
        else:
            default_index = category_ids.index(current_category_id)

        with st.form(f"edit_document_form_{document_id}"):

            updated_title = st.text_input(
                "Document title",
                value=document.get("title", ""),
                max_chars=255,
            )

            selected_category = st.selectbox(
                "Document category",
                options=category_ids,
                index=default_index,
                format_func=lambda category_id: (
                    category_names[category_id]
                ),
            )

            submitted = st.form_submit_button(
                "Save changes",
                type="primary",
                use_container_width=True,
            )

        if not submitted:
            return

        if len(updated_title.strip()) < 2:
            st.error(
                "Document title must contain at least two characters."
            )
            return

        try:
            with st.spinner("Updating document information..."):

                update_document_metadata(
                    document_id=document_id,
                    title=updated_title,
                    category_id=selected_category,
                    token=token,
                )

            st.success("Document information updated successfully.")
            st.rerun()

        except RuntimeError as error:
            st.error(str(error))


# ---------------------------------------------------------
# DOCUMENT REVIEW
# ---------------------------------------------------------

def render_document_review(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]
    review_status = document.get("review_status")
    processing_status = document.get("processing_status")

    with st.expander("Document review"):

        st.write(f"Review status: **{review_status or 'Unknown'}**")
        st.write(
            f"Processing status: **{processing_status or 'Unknown'}**"
        )

        if processing_status != "completed":
            st.info(
                "Documents must finish processing successfully "
                "before they can be approved or rejected."
            )
            return

        if review_status == "pending":

            st.markdown("**Approve this document**")

            if st.button(
                "Approve document",
                key=f"approve_document_{document_id}",
                type="primary",
                use_container_width=True,
            ):

                try:
                    with st.spinner("Approving document..."):

                        perform_document_action(
                            document_id=document_id,
                            action="approve",
                            token=token,
                        )

                    st.success("Document approved successfully.")
                    st.rerun()

                except RuntimeError as error:
                    st.error(str(error))

            st.divider()

            st.markdown("**Reject this document**")

            with st.form(f"reject_document_form_{document_id}"):

                rejection_label = st.selectbox(
                    "Rejection category",
                    options=list(REJECTION_CATEGORIES.keys()),
                )

                rejection_reason = st.text_area(
                    "Additional explanation (optional)",
                    max_chars=2000,
                    placeholder="Explain why this document is being rejected.",
                )

                reject_submitted = st.form_submit_button(
                    "Reject document",
                    use_container_width=True,
                )

            if reject_submitted:

                payload = {
                    "rejection_category": REJECTION_CATEGORIES[
                        rejection_label
                    ],
                    "rejection_reason": (
                        rejection_reason.strip() or None
                    ),
                }

                try:
                    with st.spinner("Rejecting document..."):

                        perform_document_action(
                            document_id=document_id,
                            action="reject",
                            token=token,
                            payload=payload,
                        )

                    st.success("Document rejected successfully.")
                    st.rerun()

                except RuntimeError as error:
                    st.error(str(error))

        elif review_status == "approved":

            st.success("This document is approved.")

            st.warning(
                "Revoking approval returns the document to pending "
                "review and removes its approved vectors."
            )

            confirm_revoke = st.checkbox(
                "I confirm that I want to revoke this approval.",
                key=f"confirm_revoke_{document_id}",
            )

            if st.button(
                "Revoke approval",
                key=f"revoke_approval_{document_id}",
                disabled=not confirm_revoke,
                use_container_width=True,
            ):

                try:
                    with st.spinner("Revoking approval..."):

                        perform_document_action(
                            document_id=document_id,
                            action="revoke-approval",
                            token=token,
                        )

                    st.success(
                        "Approval revoked. The document is now pending review."
                    )
                    st.rerun()

                except RuntimeError as error:
                    st.error(str(error))

        elif review_status == "rejected":

            st.error("This document has been rejected.")

            rejection_category = document.get("rejection_category")
            rejection_reason = document.get("rejection_reason")

            if rejection_category:
                st.caption(
                    f"Reason category: {rejection_category}"
                )

            if rejection_reason:
                st.write(rejection_reason)

            st.info(
                "To submit this document for a new review, "
                "upload a replacement file."
            )


# ---------------------------------------------------------
# DOCUMENT RE-UPLOAD
# ---------------------------------------------------------

def render_document_reupload(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]

    with st.expander("Replace document file"):

        st.warning(
            "Replacing the file preserves the document record and its ID. "
            "It resets the review status to pending and processes the "
            "replacement file again."
        )

        with st.form(f"replace_document_form_{document_id}"):

            uploaded_file = st.file_uploader(
                "Select replacement PDF or TXT file",
                type=["pdf", "txt"],
                key=f"replacement_file_{document_id}",
                help="Maximum file size: 10 MB.",
            )

            submitted = st.form_submit_button(
                "Replace document file",
                type="primary",
                use_container_width=True,
            )

        if not submitted:
            return

        if uploaded_file is None:
            st.error("Please select a replacement file.")
            return

        try:
            with st.spinner(
                "Replacing and processing document..."
            ):

                result = replace_document_file(
                    document_id=document_id,
                    uploaded_file=uploaded_file,
                    token=token,
                )

            st.success("Document file replaced successfully.")

            st.write(
                f"Review status: **{result.get('review_status', 'Unknown')}**"
            )

            st.write(
                f"Processing status: "
                f"**{result.get('processing_status', 'Unknown')}**"
            )

            st.rerun()

        except RuntimeError as error:
            st.error(str(error))


# ---------------------------------------------------------
# DOCUMENT DELETION
# ---------------------------------------------------------

def render_document_deletion(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]

    with st.expander("Delete document"):

        st.error(
            "Deleting a document permanently removes its database record, "
            "uploaded file, and associated indexed content."
        )

        confirmed = st.checkbox(
            "I understand that this action cannot be undone.",
            key=f"confirm_delete_{document_id}",
        )

        if st.button(
            "Permanently delete document",
            key=f"delete_document_{document_id}",
            disabled=not confirmed,
            type="primary",
            use_container_width=True,
        ):

            try:
                with st.spinner("Deleting document..."):

                    delete_document(
                        document_id=document_id,
                        token=token,
                    )

                st.success("Document deleted successfully.")
                st.rerun()

            except RuntimeError as error:
                st.error(str(error))


# ---------------------------------------------------------
# PROCESSING RETRY
# ---------------------------------------------------------

def render_processing_action(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]

    if document.get("processing_status") != "failed":
        return

    st.warning(
        "Document processing failed. You can retry processing."
    )

    if st.button(
        "Retry processing",
        key=f"retry_processing_{document_id}",
        use_container_width=True,
    ):

        try:
            with st.spinner("Retrying document processing..."):

                perform_document_action(
                    document_id=document_id,
                    action="process",
                    token=token,
                )

            st.success("Document processing completed successfully.")
            st.rerun()

        except RuntimeError as error:
            st.error(str(error))


# ---------------------------------------------------------
# COMPLETE DOCUMENT MANAGEMENT ITEM
# ---------------------------------------------------------

def render_document_management_item(
    document: dict,
    token: str,
) -> None:

    document_id = document["id"]

    # Existing document summary component.
    render_document_card(document)

    # File preview and download.
    with st.expander("Preview and download"):
        render_document_preview(
            document=document,
            token=token,
        )

    # Metadata editing.
    render_metadata_editor(
        document=document,
        token=token,
    )

    # Review, approval, rejection, and revocation.
    render_document_review(
        document=document,
        token=token,
    )

    # Replace the uploaded file.
    render_document_reupload(
        document=document,
        token=token,
    )

    # Retry failed processing.
    render_processing_action(
        document=document,
        token=token,
    )

    # Permanent deletion.
    render_document_deletion(
        document=document,
        token=token,
    )

    st.divider()


# ---------------------------------------------------------
# AUTHENTICATED DASHBOARD
# ---------------------------------------------------------

def render_authenticated_dashboard(
    admin: dict,
    token: str,
) -> None:

    render_admin_header(admin)

    st.divider()

    upload_tab, documents_tab = st.tabs(
        [
            "Upload Documents",
            "Manage Documents",
        ]
    )

    with upload_tab:
        render_upload_section()

    with documents_tab:
        render_document_section(token)


# ---------------------------------------------------------
# DASHBOARD ENTRY POINT
# ---------------------------------------------------------

def render() -> None:
    token = st.session_state.get("admin_token")

    if not token:
        render_login()
        return

    admin = get_admin_profile(token)

    if admin is None:

        st.session_state.admin_token = None
        st.session_state.current_admin = None

        st.warning(
            "Your session is invalid, expired, or inactive. "
            "Please sign in again."
        )

        render_login()
        return

    if not admin:
        return

    st.session_state.current_admin = admin

    render_authenticated_dashboard(
        admin=admin,
        token=token,
    )
