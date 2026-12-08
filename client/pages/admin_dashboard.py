
import logging

import requests
import streamlit as st

from client.components.document_card import render_document_card
from client.components.upload_form import render_upload_form


logger = logging.getLogger(__name__)

API_BASE_URL = "http://127.0.0.1:8000/api"

LOGIN_ENDPOINT = f"{API_BASE_URL}/auth/login"
PROFILE_ENDPOINT = f"{API_BASE_URL}/auth/me"
DOCUMENTS_ENDPOINT = f"{API_BASE_URL}/documents/"

REQUEST_TIMEOUT = 15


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
        if isinstance(error, dict) and isinstance(error.get("message"), str):
            return error["message"]

        return "The request could not be completed."
    except (ValueError, AttributeError):
        return "The request could not be completed."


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

        data = response.json()

        if not isinstance(data, dict):
            st.error("The server returned an invalid login response.")
            return False

        access_token = data.get("access_token")

        if not isinstance(access_token, str) or not access_token:
            st.error("The server did not return an access token.")
            return False

        st.session_state.admin_token = access_token

        return True

    except requests.exceptions.RequestException:
        logger.exception("Administrator login request failed.")
        st.error(
            "Unable to connect to the server. "
            "Please check whether the backend is running."
        )
        return False

    except ValueError:
        logger.exception("Invalid login response.")
        st.error("The server returned an invalid response.")
        return False


def get_admin_profile(token: str) -> dict | None:
    

    try:
        response = requests.get(
            PROFILE_ENDPOINT,
            headers={"Authorization": f"Bearer {token}"},
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code in (401, 403):
            return None

        response.raise_for_status()

        profile = response.json()
        if not isinstance(profile, dict):
            raise ValueError("Invalid administrator profile response.")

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

    if submitted:

        if not email.strip() or not password:
            st.warning("Please enter both your email and password.")
            return

        if login_admin(email.strip(), password):
            st.rerun()


def logout_admin() -> None:
   

    st.session_state.admin_token = None
    st.session_state.current_admin = None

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


def render_upload_section() -> None:
    

    st.subheader("Upload Knowledge Documents")

    st.write(
        "Add PDF or TXT documents to the Knowledge Hub. "
        "Uploaded documents are processed before they can "
        "be used by the public assistant."
    )

    render_upload_form()


def render_document_section(token: str) -> None:
   

    st.subheader("Manage Documents")

    try:
        response = requests.get(
            DOCUMENTS_ENDPOINT,
            headers={"Authorization": f"Bearer {token}"},
            params={
                "page": 1,
                "page_size": 10,
            },
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 401:
            st.warning(
                "Your administrator session has expired. "
                "Please sign in again."
            )
            logout_admin()
            return

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid document list response.")

        if not {"items", "total"}.issubset(data):
            raise ValueError("Invalid document list response.")

        documents = data["items"]

        if (
            not isinstance(documents, list)
            or any(not isinstance(document, dict) for document in documents)
        ):
            raise ValueError("Invalid document list response.")

        total = data["total"]

        if isinstance(total, bool) or not isinstance(total, int) or total < 0:
            raise ValueError("Invalid document count in response.")

        st.caption(f"{total} document(s) in the system")

        if not documents:
            st.info(
                "No documents have been uploaded yet."
            )
            return

        for document in documents:
            render_document_card(document)

            document_id = document.get("id")
            if (
                isinstance(document_id, bool)
                or not isinstance(document_id, int)
                or document_id <= 0
            ):
                continue

            processing_status = document.get("processing_status")
            approved_for_public = document.get("approved_for_public")

            if processing_status == "failed":
                action = "process"
                button_label = "Retry processing"
            elif (
                processing_status == "completed"
                and approved_for_public is False
            ):
                action = "approve"
                button_label = "Approve for public access"
            else:
                continue

            if st.button(
                button_label,
                key=f"document_{action}_{document_id}",
            ):
                try:
                    perform_document_action(
                        document_id=document_id,
                        action=action,
                        token=token,
                    )

                except RuntimeError as error:
                    st.error(str(error))
                    if not st.session_state.get("admin_token"):
                        st.rerun()

                else:
                    st.success(
                        "Document processing completed."
                        if action == "process"
                        else "Document approved for public access."
                    )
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


def perform_document_action(
    document_id: int,
    action: str,
    token: str,
) -> dict:
   

    if action not in {"approve", "process"}:
        raise ValueError("Unsupported document action.")

    endpoint = f"{DOCUMENTS_ENDPOINT}{document_id}/{action}"

    try:
        response = requests.post(
            endpoint,
            headers={"Authorization": f"Bearer {token}"},
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        result = response.json()
        if not isinstance(result, dict):
            raise ValueError("Invalid document action response.")

        if result.get("id") != document_id:
            raise ValueError("Invalid document action response.")

        if (
            action == "process"
            and result.get("processing_status") != "completed"
        ):
            raise ValueError("Document processing did not complete.")

        if action == "approve" and not (
            result.get("verification_status") == "verified"
            and result.get("visibility") == "public"
            and result.get("approved_for_public") is True
        ):
            raise ValueError("The document was not approved for public access.")

        return result

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "The document action timed out. Refresh the document list "
            "before trying again."
        ) from error

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(
            "Unable to connect to the document service."
        ) from error

    except requests.exceptions.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else None
        )

        if status_code == 401:
            st.session_state.admin_token = None
            st.session_state.current_admin = None
            message = "Your administrator session has expired. Please sign in again."
        elif status_code == 403:
            message = "You do not have permission to perform this action."
        else:
            message = get_error_message(error.response)

        raise RuntimeError(message) from error

    except (ValueError, requests.exceptions.JSONDecodeError) as error:
        logger.exception("Invalid document action response received.")
        raise RuntimeError(
            "The server returned an invalid document response."
        ) from error


def render_authenticated_dashboard(admin: dict, token: str) -> None:
    

    render_admin_header(admin)

    st.divider()

    upload_tab, documents_tab = st.tabs(
        ["Upload Documents", "Manage Documents"]
    )

    with upload_tab:
        render_upload_section()

    with documents_tab:
        render_document_section(token)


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
