"""
pages/4_Content_Ideas.py
--------------------------
AI (NLP rule-based) content generation: title suggestions, description +
hashtags, best upload time recommendation, thumbnail improvement tips,
and a quick audience engagement analysis.
"""

import streamlit as st
import sys
import os
from html import escape

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import require_login, hashtag_chips, page_header, section_title, card, icon
from recommendation import (
    generate_title_suggestions, generate_description, generate_hashtags,
    best_upload_time, thumbnail_suggestions, analyze_engagement,
)

st.set_page_config(page_title="Content Ideas | YouTube Growth Assistant", page_icon=":material/lightbulb:", layout="wide")
require_login()

page_header(
    "AI Content Idea Generator",
    "Get AI-generated titles, descriptions, hashtags, upload time &amp; thumbnail tips.",
    icon_name="lightbulb",
    eyebrow="Create",
)

CATEGORIES = ["Tech", "Gaming", "Vlog", "Education", "Comedy", "Music", "Fitness", "Cooking", "Finance", "Beauty"]

with card("idea_input"):
    col1, col2, col3 = st.columns([2, 1, 1], vertical_alignment="bottom")
    with col1:
        topic = st.text_input("Video Topic / Keyword", placeholder="e.g. AI Productivity Tools")
    with col2:
        category = st.selectbox("Category", CATEGORIES)
    with col3:
        generate = st.button("Generate Ideas", type="primary", icon=":material/auto_awesome:", width="stretch")

if generate:
    if not topic.strip():
        st.error("Please enter a topic or keyword.")
    else:
        tab1, tab2, tab3, tab4 = st.tabs(
            [":material/title: Titles", ":material/description: Description & Hashtags",
             ":material/schedule: Best Upload Time", ":material/image: Thumbnail Tips"]
        )

        with tab1:
            with card("titles"):
                st.markdown('<div class="card-title">AI-Suggested Titles</div>'
                            '<div class="card-sub">Pick one, or mix and match ideas.</div>',
                            unsafe_allow_html=True)
                titles = generate_title_suggestions(topic, category)
                rows = "".join(
                    f'<div class="idea-row"><div class="idea-num">{i}</div>'
                    f'<div class="idea-text">{escape(t)}</div></div>'
                    for i, t in enumerate(titles, 1)
                )
                st.markdown(rows, unsafe_allow_html=True)

        with tab2:
            col_d, col_h = st.columns([1.6, 1])
            with col_d:
                with card("description"):
                    st.markdown('<div class="card-title">AI-Generated Description</div>', unsafe_allow_html=True)
                    description = generate_description(topic, category)
                    st.text_area("Description", description, height=260, label_visibility="collapsed")
            with col_h:
                with card("hashtags"):
                    st.markdown('<div class="card-title">Suggested Hashtags</div>', unsafe_allow_html=True)
                    tags = generate_hashtags(topic, category)
                    st.markdown(hashtag_chips(tags), unsafe_allow_html=True)

        with tab3:
            with card("upload_time"):
                rec = best_upload_time(category)
                st.markdown(
                    f"""
                    <div class="card-title">Recommended Upload Time</div>
                    <div class="time-card" style="margin-top:0.6rem;">
                        <div class="time-icon">{icon("schedule")}</div>
                        <div>
                            <div class="time-window">{escape(rec['window'])}</div>
                            <div class="time-note">{escape(rec['note'])}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with tab4:
            with card("thumbnail"):
                st.markdown('<div class="card-title">Thumbnail Improvement Suggestions</div>', unsafe_allow_html=True)
                tips = thumbnail_suggestions(6)
                st.markdown(
                    "".join(f'<div class="tip-row">{icon("check_circle")}<div>{escape(tip)}</div></div>' for tip in tips),
                    unsafe_allow_html=True,
                )

section_title("Quick Engagement Analysis", "Enter a video's stats to get a quick engagement health check.")

with st.form("engagement_form"):
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        views_e = st.number_input("Views", min_value=0, value=5000, key="eng_views")
        likes_e = st.number_input("Likes", min_value=0, value=300, key="eng_likes")
    with c2:
        comments_e = st.number_input("Comments", min_value=0, value=40, key="eng_comments")
        shares_e = st.number_input("Shares", min_value=0, value=15, key="eng_shares")
    with c3:
        ctr_e = st.slider("CTR (%)", 0.0, 20.0, 5.0, step=0.1, key="eng_ctr")
        duration_e = st.number_input("Duration (sec)", min_value=10, value=600, key="eng_duration")
    with c4:
        watch_e = st.number_input("Avg Watch Time (sec)", min_value=0, value=200, key="eng_watch")
    analyze = st.form_submit_button("Analyze Engagement", type="primary", icon=":material/insights:", width="stretch")

if analyze:
    result = analyze_engagement(views_e, likes_e, comments_e, shares_e, ctr_e, watch_e, duration_e)
    c1, c2, c3 = st.columns(3)
    c1.metric("Engagement Rate", f"{result['engagement_rate_percent']}%", border=True, icon=":material/favorite:")
    c2.metric("Watch Ratio", f"{result['watch_ratio_percent']}%", border=True, icon=":material/timer:")
    c3.metric("CTR", f"{result['ctr_percent']}%", border=True, icon=":material/ads_click:")
    section_title("Recommendations")
    healthy = len(result["tips"]) == 1 and "look strong" in result["tips"][0]
    for tip in result["tips"]:
        if healthy:
            st.success(tip, icon=":material/check_circle:")
        else:
            st.warning(tip, icon=":material/tips_and_updates:")
