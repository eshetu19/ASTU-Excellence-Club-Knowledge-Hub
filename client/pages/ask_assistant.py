
import streamlit as st

from client.components.chat_interface import (
    render_chat_interface,
)


def render_intro() -> None:
    """Introduce the knowledge assistant."""

    st.title("Ask the Knowledge Assistant")

    st.write(
        "Find information about the ASTU Excellence Club "
        "by asking questions in natural language."
    )

    st.info(
        "The assistant uses available approved club documents "
        "to generate answers. When supporting evidence is "
        "unavailable, it should tell you rather than invent information."
    )


def render() -> None:
    """Render the student AI assistant page."""

    render_intro()

    st.divider()

    render_chat_interface()
