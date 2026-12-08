
import streamlit as st


def render_intro() -> None:
   

    st.title("Club Divisions")

    st.write(
        "Browse verified ASTU Excellence Club division information "
        "when it is added to the Knowledge Hub."
    )


def render_empty_state() -> None:
    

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
    

    render_intro()

    st.divider()

    render_empty_state()
