"""
pages/1_Dashboard.py
---------------------
Monthly channel growth dashboard: KPI cards, engagement charts, and a
monthly growth trend chart built from the logged-in user's saved history.
"""

import streamlit as st
import pandas as pd
import altair as alt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import require_login, centered_link, kpi, page_header, section_title, empty_state, card, GROWTH_COLORS
from database import get_history

st.set_page_config(page_title="Dashboard | YouTube Growth Assistant", page_icon=":material/space_dashboard:", layout="wide")
require_login()

page_header(
    "Channel Growth Dashboard",
    f"Overview for <b>{st.session_state.username}</b>, built from your saved predictions.",
    icon_name="space_dashboard",
    eyebrow="Overview",
)

history = get_history(st.session_state.user_id)

if history.empty:
    empty_state(
        "No prediction history yet",
        "Head to <b>AI Prediction</b> to analyze a video, or <b>Video Analysis</b> to upload a "
        "performance CSV. Your results will show up here.",
        icon_name="insights",
    )
    centered_link("pages/3_AI_Prediction.py", "Make a prediction", ":material/neurology:")
    st.stop()

history["created_at"] = pd.to_datetime(history["created_at"], format="ISO8601")
history["month"] = history["created_at"].dt.to_period("M").astype(str)

# ---------------------------------------------------------------------------
# KPI Cards
# ---------------------------------------------------------------------------
total_views = int(history["views"].sum())
total_likes = int(history["likes"].sum())
total_comments = int(history["comments"].sum())
avg_ctr = round(history["ctr_percent"].mean(), 2)
total_subs = int(history["subscribers_gained"].sum())

section_title("Key Metrics")
c1, c2, c3, c4, c5 = st.columns(5)
kpi(c1, "Total Views", f"{total_views:,}", ":material/visibility:")
kpi(c2, "Total Likes", f"{total_likes:,}", ":material/thumb_up:")
kpi(c3, "Total Comments", f"{total_comments:,}", ":material/chat:")
kpi(c4, "Avg CTR", f"{avg_ctr}%", ":material/ads_click:")
kpi(c5, "Subs Gained", f"{total_subs:,}", ":material/person_add:")

# ---------------------------------------------------------------------------
# Monthly growth trend
# ---------------------------------------------------------------------------
section_title("Monthly Growth Trend", "How your analyzed videos add up month by month.")
monthly = history.groupby("month").agg(
    views=("views", "sum"),
    likes=("likes", "sum"),
    comments=("comments", "sum"),
    subscribers_gained=("subscribers_gained", "sum"),
).reset_index().sort_values("month")

col1, col2 = st.columns(2)
with col1:
    with card("views_trend"):
        st.markdown('<div class="card-title">Views per month</div>', unsafe_allow_html=True)
        st.line_chart(monthly.set_index("month")[["views"]], color="#DC2626", x_label="Month", y_label="Views")
with col2:
    with card("subs_trend"):
        st.markdown('<div class="card-title">Subscribers gained per month</div>', unsafe_allow_html=True)
        st.bar_chart(monthly.set_index("month")[["subscribers_gained"]], color="#2563EB",
                     x_label="Month", y_label="Subscribers")

section_title("Engagement Breakdown")
col3, col4 = st.columns(2)
with col3:
    with card("engagement"):
        st.markdown('<div class="card-title">Likes &amp; comments per month</div>', unsafe_allow_html=True)
        st.bar_chart(monthly.set_index("month")[["likes", "comments"]], color=["#DC2626", "#94A3B8"],
                     x_label="Month", stack=False)
with col4:
    with card("distribution"):
        st.markdown('<div class="card-title">Predicted Growth Distribution</div>', unsafe_allow_html=True)
        growth_counts = history["predicted_growth"].value_counts().rename_axis("growth").reset_index(name="videos")
        order = [g for g in ["Low", "Medium", "High"] if g in set(growth_counts["growth"])]
        chart = (
            alt.Chart(growth_counts)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=56)
            .encode(
                x=alt.X("growth:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("videos:Q", title="Videos"),
                color=alt.Color(
                    "growth:N",
                    scale=alt.Scale(domain=list(GROWTH_COLORS), range=list(GROWTH_COLORS.values())),
                    legend=None,
                ),
                tooltip=["growth", "videos"],
            )
        )
        st.altair_chart(chart, width="stretch")

# ---------------------------------------------------------------------------
# Recent activity
# ---------------------------------------------------------------------------
section_title("Recent Activity", "Your 10 most recent predictions.")
st.dataframe(
    history[["created_at", "title", "category", "predicted_growth", "confidence", "views", "ctr_percent"]].head(10),
    width="stretch",
    hide_index=True,
    column_config={
        "created_at": st.column_config.DatetimeColumn("Date", format="MMM D, YYYY · h:mm a"),
        "title": st.column_config.TextColumn("Title", width="medium"),
        "category": "Category",
        "predicted_growth": "Growth",
        "confidence": st.column_config.ProgressColumn("Confidence", format="%.1f%%", min_value=0, max_value=100),
        "views": st.column_config.NumberColumn("Views", format="localized"),
        "ctr_percent": st.column_config.NumberColumn("CTR", format="%.2f%%"),
    },
)
