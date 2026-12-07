
import logging

import streamlit as st

from client.components.sidebar import render_sidebar


logger = logging.getLogger(__name__)


def initialize_session_state() -> None:
    """Initialize shared state for the current user session."""

    defaults = {
        "selected_page": "Home",
        "conversation_id": None,
        "admin_token": None,
        "current_admin": None,
    }

    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def render_selected_page(page_name: str) -> None:
    """Load and render the selected application page."""

    page_renderers = {
        "Home": "client.pages.home",
        "Ask Assistant": "client.pages.ask_assistant",
        "Divisions": "client.pages.divisions",
        "Tutorials": "client.pages.tutorials",
        "Community Services": "client.pages.community_services",
        "Resources": "client.pages.resources",
        "Admin Dashboard": "client.pages.admin_dashboard",
    }

    module_name = page_renderers.get(page_name)

    if module_name is None:
        st.warning("The selected page could not be found.")
        st.session_state.selected_page = "Home"
        module_name = page_renderers["Home"]

    import importlib

    page_module = importlib.import_module(module_name)
    page_module.render()


def main() -> None:
    """Application entry point."""

    st.set_page_config(
        page_title="ASTU Excellence Club Knowledge Hub",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()

    selected_page = render_sidebar()

    try:
        render_selected_page(selected_page)

    except Exception:
        logger.exception(
            "An unexpected error occurred while rendering page: %s",
            selected_page,
        )

        st.error(
            "Something went wrong while loading this page. "
            "Please try again."
        )


if __name__ == "__main__":
    main()
