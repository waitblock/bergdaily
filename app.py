from pathlib import Path

import streamlit as st


def render_header():
    images = Path(__file__).with_name("images")
    st.set_page_config(
        page_title="BergDaily",
        page_icon=images / "favicon.png",
        initial_sidebar_state="collapsed",
    )
    st.logo(images / "logo.png", size="large")
    st.html("""
    <style>
    a[data-testid="stSidebarNavLink"] {
        min-height: 44px;
    }

    a[data-testid="stSidebarNavLink"] > span {
        font-size: 20px;
    }
    
    img[data-testid="stHeaderLogo"],
    img[data-testid="stSidebarLogo"] {
        height: 60px;
        width: auto;
        margin-top: 1rem;
    }
    </style>
    """)
    st.title("BergDaily")


@st.cache_data(ttl=900, show_spinner="Loading menu...")
def load_menu():
    from fetch import fetch_meals

    return fetch_meals()


def show_menu():
    from menu import render_menu

    render_menu()


def show_chat():
    from chat import render_chat

    render_chat()


def main():
    render_header()
    page = st.navigation([
        st.Page(show_menu, title="Menu", default=True),
        st.Page(show_chat, title="Chat", url_path="chat"),
    ])
    page.run()


if __name__ == "__main__":
    main()
