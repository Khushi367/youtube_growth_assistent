"""
pages/3_AI_Prediction.py
--------------------------
Form to input a video's stats + title/category and get an ML-predicted
growth category (Low / Medium / High), with probability breakdown.
Saves the prediction to the user's history in SQLite.
"""

import streamlit as st
import pandas as pd
import altair as alt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import require_login, growth_badge, page_header, section_title, card, GROWTH_COLORS
from prediction import predict_growth
from database import save_prediction

st.set_page_config(page_title="AI Prediction | YouTube Growth Assistant", page_icon=":material/neurology:", layout="wide")
require_login()

page_header(
    "AI Video Growth Prediction",
    "Enter your video's details to predict its growth category using our trained ML model.",
    icon_name="neurology",
    eyebrow="Predict",
)

CATEGORIES = ["Tech", "Gaming", "Vlog", "Education", "Comedy", "Music", "Fitness", "Cooking", "Finance", "Beauty"]

with st.form("prediction_form"):
    st.markdown('<div class="card-title">Video details</div>', unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    with col1:
        title = st.text_input("Video Title", placeholder="e.g. Top 10 AI Tools You Need in 2026")
    with col2:
        category = st.selectbox("Category", CATEGORIES)

    col_a, col_b = st.columns(2)
    with col_a:
        duration_sec = st.number_input("Duration (seconds)", min_value=10, max_value=7200, value=600)
    with col_b:
        upload_hour = st.slider("Upload Hour (24h format)", 0, 23, 18)

    st.markdown('<div class="card-title" style="margin-top:0.6rem;">Performance stats</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        views = st.number_input("Views", min_value=0, value=5000)
    with c2:
        likes = st.number_input("Likes", min_value=0, value=400)
    with c3:
        comments = st.number_input("Comments", min_value=0, value=60)
    with c4:
        shares = st.number_input("Shares", min_value=0, value=30)
    c5, c6, c7 = st.columns([1, 1, 2])
    with c5:
        subscribers_gained = st.number_input("Subscribers Gained", min_value=0, value=50)
    with c6:
        watch_time_sec = st.number_input("Avg Watch Time (seconds)", min_value=0, value=300)
    with c7:
        ctr_percent = st.slider("CTR (%)", 0.0, 20.0, 6.0, step=0.1)

    submitted = st.form_submit_button("Predict Growth", type="primary", icon=":material/auto_awesome:", width="stretch")

if submitted:
    if not title.strip():
        st.error("Please enter a video title.")
    else:
        try:
            pred, confidence, proba = predict_growth(
                title=title, category=category, duration_sec=duration_sec,
                upload_hour=upload_hour, views=views, likes=likes, comments=comments,
                shares=shares, watch_time_sec=watch_time_sec, ctr_percent=ctr_percent,
                subscribers_gained=subscribers_gained,
            )
        except FileNotFoundError as e:
            st.error(str(e))
            st.stop()

        section_title("Result")
        res1, res2 = st.columns([1, 1.6])
        with res1:
            with card("result"):
                st.markdown('<div class="result-label">Predicted growth</div>', unsafe_allow_html=True)
                st.markdown(growth_badge(pred), unsafe_allow_html=True)
                st.markdown(
                    f'<div class="confidence-value">{confidence}%</div>'
                    '<div class="confidence-caption">Model confidence</div>',
                    unsafe_allow_html=True,
                )
                st.progress(min(max(confidence / 100, 0.0), 1.0))
        with res2:
            with card("proba"):
                st.markdown('<div class="card-title">Probability Breakdown</div>', unsafe_allow_html=True)
                proba_df = pd.DataFrame(
                    sorted(proba.items(), key=lambda x: -x[1]), columns=["growth", "probability"]
                )
                chart = (
                    alt.Chart(proba_df)
                    .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, size=22)
                    .encode(
                        y=alt.Y("growth:N", sort="-x", title=None),
                        x=alt.X("probability:Q", title="Probability (%)", scale=alt.Scale(domain=[0, 100])),
                        color=alt.Color(
                            "growth:N",
                            scale=alt.Scale(domain=list(GROWTH_COLORS), range=list(GROWTH_COLORS.values())),
                            legend=None,
                        ),
                        tooltip=["growth", alt.Tooltip("probability:Q", format=".2f")],
                    )
                    .properties(height=170)
                )
                st.altair_chart(chart, width="stretch")

        save_prediction(st.session_state.user_id, {
            "title": title, "category": category, "duration_sec": duration_sec,
            "upload_hour": upload_hour, "views": views, "likes": likes, "comments": comments,
            "shares": shares, "watch_time_sec": watch_time_sec, "ctr_percent": ctr_percent,
            "subscribers_gained": subscribers_gained, "predicted_growth": pred, "confidence": confidence,
        })
        st.success("Saved to your history. Check the **Dashboard** or **Report** page to view it.",
                   icon=":material/check_circle:")

        if pred == "Low":
            st.warning("This video is predicted for Low growth. Visit **Content Ideas** for AI title, "
                       "description, hashtag, and thumbnail suggestions to improve it.", icon=":material/lightbulb:")
        elif pred == "Medium":
            st.info("Solid, but there's room to grow. Check **Content Ideas** for optimization tips.",
                    icon=":material/trending_up:")
        else:
            st.success("Great predicted performance! Consider making this a series.", icon=":material/rocket_launch:")
