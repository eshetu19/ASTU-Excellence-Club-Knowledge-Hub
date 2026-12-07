
import streamlit as st


STUDENT_PAGES = [
    "Home",
    "Ask Assistant",
    "Divisions",
    "Tutorials",
    "Community Services",
    "Resources",
]

ADMIN_PAGES = [
    "Admin Dashboard",
]

ALL_PAGES = STUDENT_PAGES + ADMIN_PAGES


def sync_navigation_state() -> None:
    """Update the application page when sidebar selection changes."""

    st.session_state.selected_page = (
        st.session_state.navigation_selection
    )


def render_sidebar() -> str:
    """Render the application navigation sidebar."""

    with st.sidebar:

        st.markdown(
            """
            <div style="padding: 12px 0 20px 0;">
                <h2 style="margin-bottom: 4px;">
                    📚 ASTU Excellence Club
                </h2>
                <p style="color: gray; font-size: 13px;">
                    Knowledge Hub
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.markdown("### Navigation")

        # Synchronize the widget before it is instantiated.
        current_page = st.session_state.get(
            "selected_page", "Home"
        )

        if current_page not in ALL_PAGES:
            current_page = "Home"
            st.session_state.selected_page = current_page

        if (
            st.session_state.get("navigation_selection")
            != current_page
        ):
            st.session_state.navigation_selection = current_page

        selected_page = st.radio(
            label="Application navigation",
            options=ALL_PAGES,
            key="navigation_selection",
            on_change=sync_navigation_state,
            label_visibility="collapsed",
        )

        st.divider()

        st.caption("ASTU Excellence Club")
        st.caption("Knowledge. Community. Growth.")

    return selected_page
