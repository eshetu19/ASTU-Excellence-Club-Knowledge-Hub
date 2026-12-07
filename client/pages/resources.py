
import streamlit as st


def render_intro() -> None:
    """Introduce the public resources section."""

    st.title("Knowledge Resources")

    st.write(
        "Explore knowledge materials and documents related "
        "to the ASTU Excellence Club."
    )


def render_catalogue_notice() -> None:
    """Explain the current availability of the public catalogue."""

    with st.container(border=True):
        st.markdown("### 📂 Public resource catalogue")

        st.write(
            "The public document catalogue is not connected yet."
        )

        st.caption(
            "Only approved public documents should appear "
            "in this section. Document browsing will be enabled "
            "when a public catalogue endpoint is available."
        )


def render_assistant_section() -> None:
    """Direct students to the currently available discovery method."""

    st.subheader("Find information another way")

    st.write(
        "You can already ask the Knowledge Assistant questions "
        "about information contained in approved club documents."
    )

    if st.button(
        "Ask the Knowledge Assistant →",
        type="primary",
        key="resources_ask_assistant",
    ):
        st.session_state.selected_page = "Ask Assistant"
        st.rerun()


def render() -> None:
    """Render the resources page."""

    render_intro()

    st.divider()

    render_catalogue_notice()

    st.divider()

    render_assistant_section()
