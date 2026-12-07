
import streamlit as st


def render_intro() -> None:
    """Introduce the community services section."""

    st.title("Community Services")

    st.write(
        "Discover the ASTU Excellence Club's community "
        "initiatives, service activities, and opportunities "
        "to contribute to the university and wider community."
    )


def render_empty_state() -> None:
    """Display a message when no verified content is available."""

    with st.container(border=True):
        st.markdown("### 🤝 Community initiatives")

        st.write(
            "Community service information has not been "
            "published in the Knowledge Hub yet."
        )

        st.caption(
            "Verified initiatives, activities, and participation "
            "information will appear here when they are available."
        )


def render() -> None:
    """Render the community services page."""

    render_intro()

    st.divider()

    render_empty_state()
