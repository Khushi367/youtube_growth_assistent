"""
app.py
------
Main entry point for the AI-Powered YouTube Growth Assistant.

Run with:
    streamlit run app.py

Handles:
  - App-wide config + CSS
  - User registration & login (SQLite via database.py)
  - Landing/welcome screen with feature overview once logged in
  - Logout

Navigate to the other features via the sidebar pages (pages/1..5), which are
automatically discovered by Streamlit's multipage app system.
"""

import os
from html import escape

import streamlit as st
from database import init_db, create_user, verify_user
from utils import load_css, render_sidebar, icon, card

st.set_page_config(
    page_title="YouTube Growth Assistant",
    page_icon=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo_icon.svg"),
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
load_css()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None


def show_login_register():
    # No sidebar on the sign-in screen
    st.markdown(
        "<style>section[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'],"
        " [data-testid='stExpandSidebarButton'] {display: none !important;}</style>",
        unsafe_allow_html=True,
    )

    col_hero, col_gap, col_form = st.columns([1.15, 0.1, 1], vertical_alignment="center")

    with col_hero:
        st.markdown(
            f"""
            <div class="auth-hero">
                <div class="auth-brand"><span class="auth-brand-mark"></span>YouTube Growth Assistant</div>
                <div class="auth-title">Grow your channel with <span class="accent">data, not guesswork.</span></div>
                <div class="auth-subtitle">
                    AI-powered analytics, growth predictions and content ideas for creators,
                    all in one simple workspace.
                </div>
                <div class="auth-point">{icon("neurology")} Predict Low / Medium / High growth with ML</div>
                <div class="auth-point">{icon("monitoring")} Analyze views, CTR, watch time &amp; engagement</div>
                <div class="auth-point">{icon("lightbulb")} Generate titles, hashtags &amp; upload times</div>
                <div class="auth-point">{icon("description")} Export polished CSV &amp; PDF reports</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_form:
        with card("auth"):
            st.markdown(
                '<div class="form-title">Welcome</div>'
                '<div class="form-sub">Sign in or create a free account to get started.</div>',
                unsafe_allow_html=True,
            )
            tab_login, tab_register = st.tabs([":material/login: Login", ":material/person_add: Register"])

            with tab_login:
                with st.form("login_form", border=False):
                    username = st.text_input("Username", placeholder="Your username")
                    password = st.text_input("Password", type="password", placeholder="Your password")
                    submitted = st.form_submit_button("Log In", type="primary", width="stretch")
                    if submitted:
                        if not username or not password:
                            st.error("Please fill in both fields.")
                        else:
                            user = verify_user(username, password)
                            if user:
                                st.session_state.logged_in = True
                                st.session_state.user_id = user["id"]
                                st.session_state.username = user["username"]
                                st.success(f"Welcome back, {user['username']}!")
                                st.rerun()
                            else:
                                st.error("Invalid username or password.")

            with tab_register:
                with st.form("register_form", border=False):
                    new_username = st.text_input("Choose a Username")
                    new_email = st.text_input("Email")
                    channel_name = st.text_input("Channel Name (optional)")
                    c1, c2 = st.columns(2)
                    with c1:
                        new_password = st.text_input("Choose a Password", type="password")
                    with c2:
                        confirm_password = st.text_input("Confirm Password", type="password")
                    submitted = st.form_submit_button("Create Account", type="primary", width="stretch")
                    if submitted:
                        if not new_username or not new_email or not new_password:
                            st.error("Please fill in all required fields.")
                        elif new_password != confirm_password:
                            st.error("Passwords do not match.")
                        elif len(new_password) < 6:
                            st.error("Password must be at least 6 characters.")
                        else:
                            ok, msg = create_user(new_username, new_email, new_password, channel_name)
                            if ok:
                                st.success(msg)
                            else:
                                st.error(msg)


FEATURES = [
    ("pages/1_Dashboard.py", "space_dashboard", "red", "Dashboard",
     "Monthly growth overview, KPI cards, engagement & growth trend charts."),
    ("pages/2_Video_Analysis.py", "monitoring", "blue", "Video Analysis",
     "Upload a performance CSV and analyze views, likes, CTR, watch time & more."),
    ("pages/3_AI_Prediction.py", "neurology", "violet", "AI Prediction",
     "Predict whether a video will get Low / Medium / High growth using ML."),
    ("pages/4_Content_Ideas.py", "lightbulb", "amber", "Content Ideas",
     "AI-generated titles, descriptions, hashtags, best upload time & thumbnail tips."),
    ("pages/5_Report.py", "description", "teal", "Report",
     "Download your growth history as a CSV or a polished PDF report."),
]


def show_welcome():
    render_sidebar()

    st.markdown(
        f"""
        <div class="welcome-hero">
            <div class="welcome-eyebrow">{icon("waving_hand")} Welcome back</div>
            <h1>Hi {escape(st.session_state.username)}, ready to grow?</h1>
            <p>Here's what you can do with your AI Growth Assistant. Pick a tool below to get started.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(3)
    for i, (page, icon_name, tone, title, desc) in enumerate(FEATURES):
        with cols[i % 3]:
            with card(f"feature_{i}"):
                st.markdown(
                    f"""
                    <div class="feature-icon {tone}">{icon(icon_name)}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-desc">{desc}</div>
                    """,
                    unsafe_allow_html=True,
                )
                st.page_link(page, label=f"Open {title}", icon=":material/arrow_forward:")

    st.info(
        "New here? Start with **AI Prediction** to try a growth prediction, "
        "or **Video Analysis** to upload your performance CSV.",
        icon=":material/tips_and_updates:",
    )


if st.session_state.logged_in:
    show_welcome()
else:
    show_login_register()
