
import streamlit as st


def render_intro() -> None:
    

    st.title("Community Services")

    st.write(
        "Browse verified information about ASTU Excellence Club "
        "community services when it is available."
    )


def render_empty_state() -> None:
   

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
    

    render_intro()

    st.divider()

    render_empty_state()
