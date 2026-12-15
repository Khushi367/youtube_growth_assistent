"""
utils.py
--------
Small shared helpers used by app.py and every page in pages/:
  - load_css(): injects assets/style.css (+ the icon font) into the Streamlit app
  - require_login(): guards a page so it can only be viewed while logged in
  - render_sidebar(): logo, navigation and the logged-in user card
  - page_header() / section_title() / empty_state(): consistent page chrome
  - kpi() / kpi_card() / growth_badge() / hashtag_chips(): reusable UI snippets
"""

import os
from html import escape

import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSS_PATH = os.path.join(BASE_DIR, "assets", "style.css")
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo.svg")
LOGO_ICON_PATH = os.path.join(BASE_DIR, "assets", "logo_icon.svg")

# Colors shared with charts (keep in sync with .streamlit/config.toml)
GROWTH_COLORS = {"Low": "#DC2626", "Medium": "#D97706", "High": "#16A34A"}

# Material Symbols used inside our own HTML snippets. Google Fonts only ships
# the glyphs listed here, so the icon font stays tiny. (Must be sorted.)
_ICON_NAMES = sorted({
    "auto_awesome", "bolt", "check_circle", "description", "insights",
    "lightbulb", "lock", "monitoring", "neurology", "schedule",
    "space_dashboard", "tag", "trending_up", "waving_hand",
})
_ICON_FONT_URL = (
    "https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:"
    "opsz,wght,FILL,GRAD@24,500,0,0&icon_names=" + ",".join(_ICON_NAMES) + "&display=block"
)

# Sidebar navigation: (script path, label, material icon)
NAV_ITEMS = [
    ("app.py", "Home", ":material/home:"),
    ("pages/1_Dashboard.py", "Dashboard", ":material/space_dashboard:"),
    ("pages/2_Video_Analysis.py", "Video Analysis", ":material/monitoring:"),
    ("pages/3_AI_Prediction.py", "AI Prediction", ":material/neurology:"),
    ("pages/4_Content_Ideas.py", "Content Ideas", ":material/lightbulb:"),
    ("pages/5_Report.py", "Report", ":material/description:"),
]


def icon(name: str, extra_class: str = "") -> str:
    """HTML for a Material Symbols icon (name must be listed in _ICON_NAMES)."""
    return f'<span class="ms {extra_class}">{name}</span>'


def load_css():
    st.markdown(f'<link rel="stylesheet" href="{_ICON_FONT_URL}">', unsafe_allow_html=True)
    if os.path.exists(CSS_PATH):
        with open(CSS_PATH, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def _logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None


def render_sidebar():
    """Logo + navigation + user card. Shown on every page once logged in."""
    if os.path.exists(LOGO_PATH):
        st.logo(LOGO_PATH, size="large", icon_image=LOGO_ICON_PATH)

    with st.sidebar:
        st.markdown('<div class="nav-caption">Menu</div>', unsafe_allow_html=True)
        for page, label, nav_icon in NAV_ITEMS:
            st.page_link(page, label=label, icon=nav_icon, width="stretch")

        st.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)
        username = st.session_state.get("username") or ""
        initials = escape(username[:2].upper() or "?")
        st.markdown(
            f"""
            <div class="user-card">
                <div class="user-avatar">{initials}</div>
                <div>
                    <div class="user-name">{escape(username)}</div>
                    <div class="user-status"><span class="dot"></span>Signed in</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Log out", icon=":material/logout:", width="stretch", key="sidebar_logout"):
            _logout()
            st.switch_page("app.py")


def require_login():
    """Call at the top of every page in pages/. Stops execution with a friendly
    message if the user isn't logged in."""
    load_css()
    if not st.session_state.get("logged_in"):
        st.markdown(
            f"""
            <div class="locked-card">
                <div class="locked-icon">{icon("lock")}</div>
                <h3>Please log in to continue</h3>
                <p>This section is available once you sign in to your Growth Assistant account.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        centered_link("app.py", "Go to login", ":material/login:")
        st.stop()
    render_sidebar()


# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------

def page_header(title: str, subtitle: str = "", icon_name: str = "insights", eyebrow: str = ""):
    eyebrow_html = f'<div class="page-eyebrow">{escape(eyebrow)}</div>' if eyebrow else ""
    subtitle_html = f'<p class="page-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-icon">{icon(icon_name)}</div>
            <div>
                {eyebrow_html}
                <h1 class="page-title">{escape(title)}</h1>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, subtitle: str = ""):
    sub = f'<div class="section-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="section-head"><div class="section-title">{escape(title)}</div>{sub}</div>',
        unsafe_allow_html=True,
    )


def empty_state(title: str, message: str, icon_name: str = "insights"):
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="empty-icon">{icon(icon_name)}</div>
            <h3>{escape(title)}</h3>
            <p>{message}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def centered_link(page: str, label: str, link_icon: str):
    """A page link shown as a centered pill button (used under empty/locked states)."""
    with st.container(horizontal_alignment="center", key=f"cta_{label.replace(' ', '_').lower()}"):
        st.page_link(page, label=label, icon=link_icon)


def card(key: str):
    """A white, bordered card container. Use as `with card("name"):`."""
    return st.container(border=True, key=f"card_{key}")


# ---------------------------------------------------------------------------
# Small components
# ---------------------------------------------------------------------------

def kpi(col, label: str, value: str, icon_name: str | None = None, help_text: str | None = None):
    """Render a KPI tile (native st.metric) inside the given column."""
    col.metric(label, value, icon=icon_name, help=help_text, border=True)


def kpi_card(label: str, value: str) -> str:
    """HTML KPI tile (kept for backwards compatibility)."""
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{escape(label)}</div>
        <div class="kpi-value">{escape(value)}</div>
    </div>
    """


def growth_badge(label: str) -> str:
    css_class = {"High": "growth-high", "Medium": "growth-medium", "Low": "growth-low"}.get(label, "growth-medium")
    return (
        f'<span class="growth-badge {css_class}">'
        f'<span class="growth-dot"></span>{escape(str(label))} Growth</span>'
    )


def hashtag_chips(tags: list) -> str:
    chips = "".join(f'<span class="hashtag-chip">{escape(t)}</span>' for t in tags)
    return f'<div class="chip-row">{chips}</div>'
