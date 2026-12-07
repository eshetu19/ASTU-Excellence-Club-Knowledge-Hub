
import streamlit as st


def navigate_to(page_name: str) -> None:
    """Navigate to another application page."""

    st.session_state.selected_page = page_name

    st.rerun()


def render_hero_section() -> None:
    """Render the Knowledge Hub introduction."""

    st.markdown(
        """
        <div style="
            padding: 38px 32px;
            border-radius: 14px;
            background: linear-gradient(
                120deg,
                #142D4E,
                #234D72
            );
            color: white;
            margin-bottom: 28px;
        ">
            <p style="
                color: #B8D8EF;
                font-size: 13px;
                font-weight: 600;
                letter-spacing: 2px;
                text-transform: uppercase;
            ">
                ASTU Excellence Club
            </p>

            <h1 style="
                color: white;
                font-size: 36px;
                margin-bottom: 12px;
            ">
                Your Knowledge Hub
            </h1>

            <p style="
                color: #E0EAF3;
                font-size: 16px;
                max-width: 650px;
                line-height: 1.7;
            ">
                Discover club information, explore learning resources,
                and get reliable answers to your questions — all
                in one place.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_assistant_section() -> None:
    """Introduce the AI knowledge assistant."""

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
    """Display the main knowledge hub features."""

    st.subheader("Explore the Knowledge Hub")

    features = [
        {
            "icon": "🏛️",
            "title": "Club Divisions",
            "description": (
                "Explore the club's divisions and "
                "learn about their responsibilities."
            ),
            "page": "Divisions",
        },
        {
            "icon": "📚",
            "title": "Tutorials",
            "description": (
                "Discover learning materials and "
                "educational opportunities."
            ),
            "page": "Tutorials",
        },
        {
            "icon": "🤝",
            "title": "Community Services",
            "description": (
                "Explore community initiatives and "
                "club service information."
            ),
            "page": "Community Services",
        },
        {
            "icon": "📂",
            "title": "Resources",
            "description": (
                "Browse available documents and "
                "official knowledge resources."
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
    """Explain how students can use the Knowledge Hub."""

    st.divider()

    st.subheader("How to use the Knowledge Hub")

    steps = [
        (
            "01",
            "Explore",
            "Browse the available club information and resources.",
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
    """Render the Knowledge Hub landing page."""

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
