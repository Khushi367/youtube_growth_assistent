"""
pages/2_Video_Analysis.py
---------------------------
Upload a YouTube video performance CSV and analyze views, likes, comments,
shares, watch time, CTR and subscribers gained with interactive charts.

Expected CSV columns (case-insensitive, flexible naming handled below):
    title, category, duration_sec, upload_hour, views, likes, comments,
    shares, watch_time_sec, ctr_percent, subscribers_gained
"""

import streamlit as st
import pandas as pd
import altair as alt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import require_login, kpi, page_header, section_title, empty_state, card

st.set_page_config(page_title="Video Analysis | YouTube Growth Assistant", page_icon=":material/monitoring:", layout="wide")
require_login()

page_header(
    "Video Performance Analysis",
    "Upload your YouTube video performance CSV to get an instant breakdown.",
    icon_name="monitoring",
    eyebrow="Analyze",
)

COLUMN_ALIASES = {
    "title": ["title", "video_title", "video title"],
    "category": ["category", "genre", "niche"],
    "duration_sec": ["duration_sec", "duration", "duration_seconds"],
    "upload_hour": ["upload_hour", "hour", "publish_hour"],
    "views": ["views", "view_count"],
    "likes": ["likes", "like_count"],
    "comments": ["comments", "comment_count"],
    "shares": ["shares", "share_count"],
    "watch_time_sec": ["watch_time_sec", "watch_time", "avg_watch_time"],
    "ctr_percent": ["ctr_percent", "ctr", "click_through_rate"],
    "subscribers_gained": ["subscribers_gained", "subs_gained", "new_subscribers"],
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    rename_map = {}
    for standard, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_norm = alias.strip().lower().replace(" ", "_")
            if alias_norm in df.columns and standard not in df.columns:
                rename_map[alias_norm] = standard
    return df.rename(columns=rename_map)


sample_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "youtube_data.csv")

col_up, col_help = st.columns([1.6, 1])
with col_up:
    with card("upload"):
        st.markdown(
            '<div class="card-title">Upload your data</div>'
            '<div class="card-sub">A CSV export with one row per video.</div>',
            unsafe_allow_html=True,
        )
        uploaded_file = st.file_uploader("Upload video performance CSV", type=["csv"], label_visibility="collapsed")
with col_help:
    with card("format"):
        st.markdown(
            '<div class="card-title">Need a sample CSV format?</div>'
            '<div class="card-sub">Your file should include columns similar to:</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            "`title`, `category`, `duration_sec`, `upload_hour`, `views`, `likes`, `comments`, "
            "`shares`, `watch_time_sec`, `ctr_percent`, `subscribers_gained`"
        )
        if os.path.exists(sample_path):
            with open(sample_path, "rb") as f:
                st.download_button("Download Sample CSV", f, file_name="sample_youtube_data.csv",
                                   icon=":material/download:", width="stretch")

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
        df = normalize_columns(raw_df)
    except Exception as e:
        st.error(f"Could not read CSV: {e}")
        st.stop()

    numeric_cols = ["views", "likes", "comments", "shares", "watch_time_sec", "ctr_percent", "subscribers_gained"]
    missing = [c for c in numeric_cols if c not in df.columns]
    if missing:
        st.error(f"Your CSV is missing required columns: {', '.join(missing)}")
        st.stop()

    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    st.success(f"Loaded {len(df)} videos successfully.", icon=":material/check_circle:")

    # KPI summary
    section_title("Key Metrics (Aggregate)")
    c1, c2, c3, c4, c5 = st.columns(5)
    kpi(c1, "Total Views", f"{int(df['views'].sum()):,}", ":material/visibility:")
    kpi(c2, "Total Likes", f"{int(df['likes'].sum()):,}", ":material/thumb_up:")
    kpi(c3, "Total Comments", f"{int(df['comments'].sum()):,}", ":material/chat:")
    kpi(c4, "Avg CTR", f"{round(df['ctr_percent'].mean(), 2)}%", ":material/ads_click:")
    kpi(c5, "Subs Gained", f"{int(df['subscribers_gained'].sum()):,}", ":material/person_add:")

    # Engagement rate & watch ratio (engineered)
    df["engagement_rate_%"] = ((df["likes"] + df["comments"] + df["shares"]) / df["views"].replace(0, 1) * 100).round(2)
    if "duration_sec" in df.columns:
        df["watch_ratio_%"] = (df["watch_time_sec"] / df["duration_sec"].replace(0, 1) * 100).round(2)

    section_title("Views vs Engagement")
    col1, col2 = st.columns(2)
    with col1:
        with card("top_views"):
            st.markdown('<div class="card-title">Top 10 Videos by Views</div>', unsafe_allow_html=True)
            if "title" in df.columns:
                top_views = df.nlargest(10, "views")[["title", "views"]]
                st.bar_chart(top_views, x="title", y="views", horizontal=True, color="#DC2626",
                             x_label="", y_label="Views", sort="-views", height=320)
            else:
                st.bar_chart(df.nlargest(10, "views")[["views"]], color="#DC2626")
    with col2:
        with card("ctr_dist"):
            st.markdown('<div class="card-title">CTR Distribution</div>', unsafe_allow_html=True)
            ctr_chart = (
                alt.Chart(df[["ctr_percent"]])
                .mark_bar(color="#2563EB", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("ctr_percent:Q", bin=alt.Bin(maxbins=20), title="CTR (%)"),
                    y=alt.Y("count():Q", title="Videos"),
                    tooltip=[alt.Tooltip("count():Q", title="Videos")],
                )
            )
            st.altair_chart(ctr_chart.properties(height=320), width="stretch")

    section_title("Engagement Rate by Video", "(likes + comments + shares) / views")
    with card("engagement_by_video"):
        if "title" in df.columns:
            st.bar_chart(df.set_index("title")["engagement_rate_%"], color="#0D9488", y_label="Engagement rate (%)")
        else:
            st.bar_chart(df["engagement_rate_%"], color="#0D9488", y_label="Engagement rate (%)")

    if "category" in df.columns:
        section_title("Performance by Category")
        cat_summary = df.groupby("category").agg(
            avg_views=("views", "mean"),
            avg_ctr=("ctr_percent", "mean"),
            avg_engagement=("engagement_rate_%", "mean"),
        ).round(2)
        col3, col4 = st.columns([1, 1.2])
        with col3:
            st.dataframe(
                cat_summary,
                width="stretch",
                column_config={
                    "avg_views": st.column_config.NumberColumn("Avg views", format="localized"),
                    "avg_ctr": st.column_config.NumberColumn("Avg CTR", format="%.2f%%"),
                    "avg_engagement": st.column_config.NumberColumn("Avg engagement", format="%.2f%%"),
                },
            )
        with col4:
            with card("cat_views"):
                st.markdown('<div class="card-title">Average views by category</div>', unsafe_allow_html=True)
                st.bar_chart(cat_summary["avg_views"], color="#7C3AED", x_label="", y_label="Avg views")

    section_title("Full Data")
    st.dataframe(df, width="stretch")

    st.session_state["last_uploaded_df"] = df
    st.info("Tip: Head to **AI Prediction** to predict growth for individual videos from this list, "
            "or **Report** to export insights.", icon=":material/tips_and_updates:")
else:
    empty_state(
        "No file uploaded yet",
        "Upload a CSV file above to begin analysis. Not sure about the format? Grab the sample CSV.",
        icon_name="monitoring",
    )
