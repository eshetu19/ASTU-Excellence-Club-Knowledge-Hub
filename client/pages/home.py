
import streamlit as st


def navigate_to(page_name: str) -> None:
    st.session_state.selected_page = page_name
    st.session_state.navigation_selection = page_name
    st.rerun()


def render_hero_section() -> None:
    

    hero_html = (
        '<div style="padding: 38px 32px; border-radius: 14px; '
        'background: linear-gradient(120deg, #142D4E, #234D72); '
        'color: white; margin-bottom: 28px;">'
        '<p style="color: #B8D8EF; font-size: 13px; font-weight: 600; '
        'letter-spacing: 2px; text-transform: uppercase;">'
        'ASTU Excellence Club</p>'
        '<h1 style="color: white; font-size: 36px; margin-bottom: 12px;">'
        'Your Knowledge Hub</h1>'
        '<p style="color: #E0EAF3; font-size: 16px; max-width: 650px; '
        'line-height: 1.7;">'
        'Discover verified club information, explore learning resources, '
        'and get reliable answers to your questions — all in one place.'
        '</p></div>'
    )

    st.markdown(
        hero_html,
        unsafe_allow_html=True,
    )


def render_assistant_section() -> None:
    

    st.subheader("Your AI Knowledge Assistant")

    st.write(
        "Have questions about the ASTU Excellence Club? "
        "Ask our knowledge assistant to find relevant information "
        "from the available club documents."
    )

    if st.button(
        "Ask the Assistant →",
        type="primary",
        use_container_width=False,
    ):
        navigate_to("Ask Assistant")


def render_feature_cards() -> None:
   

    st.subheader("Explore the Knowledge Hub")

    features = [
        {
            "icon": "🏛️",
            "title": "Club Divisions",
            "description": (
                "View verified division information added "
                "to the Knowledge Hub."
            ),
            "page": "Divisions",
        },
        {
            "icon": "📚",
            "title": "Tutorials",
            "description": (
                "Browse verified tutorials and learning "
                "materials when available."
            ),
            "page": "Tutorials",
        },
        {
            "icon": "🤝",
            "title": "Community Services",
            "description": (
                "Find verified information about community "
                "services when available."
            ),
            "page": "Community Services",
        },
        {
            "icon": "📂",
            "title": "Resources",
            "description": (
                "Check for approved knowledge resources "
                "in the public catalogue."
            ),
            "page": "Resources",
        },
    ]

    columns = st.columns(2)

    for index, feature in enumerate(features):

        with columns[index % 2]:

            with st.container(border=True):

                st.markdown(
                    f"### {feature['icon']} {feature['title']}"
                )

                st.write(feature["description"])

                if st.button(
                    f"Explore {feature['title']} →",
                    key=f"home_feature_{index}",
                    use_container_width=True,
                ):
                    navigate_to(feature["page"])


def render_information_section() -> None:
  

    st.divider()

    st.subheader("How to use the Knowledge Hub")

    steps = [
        (
            "01",
            "Explore",
            "Browse verified club information and resources when available.",
        ),
        (
            "02",
            "Ask",
            "Use the AI assistant to find answers to your questions.",
        ),
        (
            "03",
            "Discover",
            "Follow the supporting sources to explore information further.",
        ),
    ]

    columns = st.columns(3)

    for column, (number, title, description) in zip(columns, steps):

        with column:

            st.markdown(
                f"### {number}"
            )

            st.markdown(
                f"**{title}**"
            )

            st.caption(description)


def render() -> None:
    

    st.title("Welcome to the Knowledge Hub")

    render_hero_section()

    render_assistant_section()

    st.divider()

    render_feature_cards()

    render_information_section()

    st.divider()

    st.caption(
        "ASTU Excellence Club Knowledge Hub · "
        "Knowledge. Community. Growth."
    )
