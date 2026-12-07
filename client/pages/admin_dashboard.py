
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


def get_error_message(response: requests.Response) -> str:
    """Extract a useful error message from an API response."""

    try:
        data = response.json()
        return data.get(
            "detail",
            "The request could not be completed."
        )
    except (ValueError, AttributeError):
        return "The request could not be completed."


def login_admin(email: str, password: str) -> bool:
    """Authenticate an administrator and save the access token."""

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
        access_token = data.get("access_token")

        if not access_token:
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
    """Retrieve the authenticated administrator's profile."""

    try:
        response = requests.get(
            PROFILE_ENDPOINT,
            headers={"Authorization": f"Bearer {token}"},
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 401:
            return None

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException:
        logger.exception("Unable to retrieve administrator profile.")
        st.error("Unable to load your administrator profile.")
        return {}

    except ValueError:
        logger.exception("Invalid administrator profile response.")
        st.error("The server returned an invalid profile response.")
        return {}


def render_login() -> None:
    """Render the administrator login form."""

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
    """Clear the administrator's session."""

    st.session_state.admin_token = None
    st.session_state.current_admin = None

    st.rerun()


def render_admin_header(admin: dict) -> None:
    """Display administrator information and logout action."""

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
    """Render the reusable document upload component."""

    st.subheader("Upload Knowledge Documents")

    st.write(
        "Add PDF or TXT documents to the Knowledge Hub. "
        "Uploaded documents are processed before they can "
        "be used by the public assistant."
    )

    render_upload_form()


def render_document_section(token: str) -> None:
    """Retrieve and display administrator-managed documents."""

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

        documents = data.get("items", [])
        total = data.get("total", len(documents))

        st.caption(f"{total} document(s) in the system")

        if not documents:
            st.info(
                "No documents have been uploaded yet."
            )
            return

        for document in documents:
            render_document_card(document)

    except requests.exceptions.RequestException:
        logger.exception("Unable to retrieve documents.")
        st.error(
            "Unable to load documents. "
            "Please check the backend connection."
        )

    except (ValueError, AttributeError):
        logger.exception("Invalid document list response.")
        st.error("The server returned an invalid document list.")


def render_authenticated_dashboard(admin: dict, token: str) -> None:
    """Render all authenticated administrator features."""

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
    """Render the administrator dashboard."""

    token = st.session_state.get("admin_token")

    if not token:
        render_login()
        return

    admin = get_admin_profile(token)

    if admin is None:
        st.session_state.admin_token = None
        st.session_state.current_admin = None

        st.warning(
            "Your session is invalid or expired. "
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
