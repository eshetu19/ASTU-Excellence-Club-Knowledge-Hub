
import streamlit as st


def render_intro() -> None:
    """Introduce the tutorials section."""

    st.title("Learning Tutorials")

    st.write(
        "Discover educational materials, guides, and learning "
        "resources shared through the ASTU Excellence Club."
    )


def render_empty_state() -> None:
    """Display a message when tutorials are unavailable."""

    with st.container(border=True):

        st.markdown("### 📚 Learning resources")

        st.write(
            "Tutorial materials have not been published "
            "in the Knowledge Hub yet."
        )

        st.caption(
            "Verified tutorials and learning materials will "
            "be displayed here when they become available."
        )


def render() -> None:
    """Render the tutorials page."""

    render_intro()

    st.divider()

    render_empty_state()
