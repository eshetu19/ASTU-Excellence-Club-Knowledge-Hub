
import streamlit as st


def render_intro() -> None:
    """Introduce the divisions section."""

    st.title("Club Divisions")

    st.write(
        "Explore the different divisions of the ASTU Excellence "
        "Club and learn about their responsibilities, activities, "
        "and contributions."
    )


def render_empty_state() -> None:
    """Display a message when division information is unavailable."""

    with st.container(border=True):

        st.markdown("### 🏛️ Division information")

        st.write(
            "Division information is not available in the "
            "Knowledge Hub yet."
        )

        st.caption(
            "Verified division profiles will appear here once "
            "they have been added to the knowledge base."
        )


def render() -> None:
    """Render the club divisions page."""

    render_intro()

    st.divider()

    render_empty_state()
