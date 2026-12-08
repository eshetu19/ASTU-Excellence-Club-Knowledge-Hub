
import streamlit as st


def render_intro() -> None:
    

    st.title("Learning Tutorials")

    st.write(
        "Find verified tutorials and learning resources in the "
        "Knowledge Hub when they are available."
    )


def render_empty_state() -> None:
   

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
    

    render_intro()

    st.divider()

    render_empty_state()
