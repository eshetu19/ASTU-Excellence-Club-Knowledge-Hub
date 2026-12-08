
from pathlib import Path

import streamlit as st



STUDENT_PAGES = [
    "Home",
    "Ask Assistant",
    "Divisions",
    "Tutorials",
    "Community Services",
    "Resources",
]

ADMIN_PAGES = ["Admin Dashboard"]

ALL_PAGES = STUDENT_PAGES + ADMIN_PAGES

PAGE_ICONS = {
    "Home": "⌂",
    "Ask Assistant": "✦",
    "Divisions": "▦",
    "Tutorials": "▤",
    "Community Services": "♡",
    "Resources": "▣",
    "Admin Dashboard": "⚙",
}

LOGO_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "AEC logo.jpg"
)



def navigate_to(page_name: str) -> None:
    

    if page_name not in ALL_PAGES:
        return

    st.session_state.selected_page = page_name
    st.session_state.navigation_selection = page_name

    st.rerun()



def render_branding() -> None:
    

    if LOGO_PATH.exists():
        _, logo_col, _ = st.columns([2, 2, 1])

        with logo_col:
            st.image(
               str(LOGO_PATH),
               width=50,
         )
    else:
        st.error("Club logo could not be loaded.")

    st.markdown(
        """
        <div style="text-align: center; margin-top: -8px;">
            <p style="
                font-size: 13px;
                color: #AAB7C5;
                margin: 0;
                letter-spacing: 1px;
            ">
                KNOWLEDGE HUB
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()



def render_navigation_group(
    title: str,
    pages: list[str],
    current_page: str,
) -> None:
    

    st.markdown(
        f"""
        <p style="
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.2px;
            color: #8493A5;
            margin-bottom: 10px;
        ">
            {title.upper()}
        </p>
        """,
        unsafe_allow_html=True,
    )

    for page in pages:
        icon = PAGE_ICONS[page]
        is_active = page == current_page

        if st.button(
            f"{icon}   {page}",
            key=f"nav_{page.lower().replace(' ', '_')}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            if not is_active:
                navigate_to(page)


def inject_sidebar_styles() -> None:
    st.markdown(
        """
        <style>
       
        .st-key-sidebar_navigation [data-testid="stVerticalBlock"] {
            gap: 0.35rem;
        }

        
        .st-key-sidebar_navigation [data-testid="stButton"] {
            margin: 0;
        }

        
        .st-key-sidebar_navigation .stButton > button {
            padding: 0.4rem 0.7rem;
            min-height: 2.3rem;
            border-radius: 8px;
        }

        
        .st-key-sidebar_navigation .stButton > button[kind="primary"] {
            background-color: #16A34A;
            border-color: #16A34A;
            color: white;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
def render_sidebar() -> str:
    

    current_page = st.session_state.get(
        "selected_page",
        "Home",
    )

    if current_page not in ALL_PAGES:
        current_page = "Home"
        st.session_state.selected_page = current_page

    st.session_state.navigation_selection = current_page

    with st.sidebar:

         render_branding()

         inject_sidebar_styles()

         with st.container(key="sidebar_navigation"):

              render_navigation_group(
                   title="Main Menu",
                   pages=STUDENT_PAGES,
                   current_page=current_page,
                )

         st.divider()

         render_navigation_group(
            title="Administration",
            pages=ADMIN_PAGES,
            current_page=current_page,
        )

         st.divider()

         st.caption("ASTU Excellence Club")
         st.caption("Knowledge. Community. Growth.")

        

    return current_page
