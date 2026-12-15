"""
pages/5_Report.py
--------------------
Lets the user download their prediction history as a CSV, or as a
polished PDF growth report (built with reportlab).
"""

import streamlit as st
import pandas as pd
import sys
import os
import io
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import require_login, centered_link, page_header, section_title, empty_state, card, kpi
from database import get_history

st.set_page_config(page_title="Report | YouTube Growth Assistant", page_icon=":material/description:", layout="wide")
require_login()

page_header(
    "Growth Report",
    "Export your prediction history as a CSV or a polished PDF report.",
    icon_name="description",
    eyebrow="Export",
)

history = get_history(st.session_state.user_id)

if history.empty:
    empty_state(
        "No history yet",
        "Run a few predictions on the <b>AI Prediction</b> page first, then come back to export them.",
        icon_name="description",
    )
    centered_link("pages/3_AI_Prediction.py", "Make a prediction", ":material/neurology:")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
kpi(k1, "Videos Analyzed", f"{len(history):,}", ":material/video_library:")
kpi(k2, "Total Views", f"{int(history['views'].sum()):,}", ":material/visibility:")
kpi(k3, "Avg CTR", f"{round(history['ctr_percent'].mean(), 2)}%", ":material/ads_click:")
kpi(k4, "Subscribers Gained", f"{int(history['subscribers_gained'].sum()):,}", ":material/person_add:")

section_title("Download", "Each click generates a fresh, timestamped file.")
col1, col2 = st.columns(2)

# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
with col1, card("csv_export"):
    st.markdown('<div class="card-title">CSV Export</div>'
                '<div class="card-sub">Raw data for Excel, Google Sheets or your own analysis.</div>',
                unsafe_allow_html=True)
    csv_buffer = io.StringIO()
    history.to_csv(csv_buffer, index=False)
    st.download_button(
        "Download CSV Report",
        data=csv_buffer.getvalue(),
        file_name=f"youtube_growth_report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
        icon=":material/table_view:",
        width="stretch",
    )

# ---------------------------------------------------------------------------
# PDF export (reportlab)
# ---------------------------------------------------------------------------
with col2, card("pdf_export"):
    st.markdown('<div class="card-title">PDF Export</div>'
                '<div class="card-sub">A formatted report with summary KPIs and your video history.</div>',
                unsafe_allow_html=True)

    def build_pdf(df: pd.DataFrame, username: str) -> bytes:
        from reportlab.lib.pagesizes import landscape, A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
        )

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer, pagesize=landscape(A4),
            leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#DC2626"))
        elements = []

        elements.append(Paragraph("YouTube Growth Assistant - Growth Report", title_style))
        elements.append(Paragraph(f"Creator: {username}", styles["Normal"]))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
        elements.append(Spacer(1, 0.5 * cm))

        # Summary KPIs
        summary_data = [
            ["Total Videos Analyzed", str(len(df))],
            ["Total Views", f"{int(df['views'].sum()):,}"],
            ["Total Likes", f"{int(df['likes'].sum()):,}"],
            ["Total Comments", f"{int(df['comments'].sum()):,}"],
            ["Avg CTR", f"{round(df['ctr_percent'].mean(), 2)}%"],
            ["Subscribers Gained", f"{int(df['subscribers_gained'].sum()):,}"],
        ]
        summary_table = Table(summary_data, colWidths=[6 * cm, 6 * cm])
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
            ("TEXTCOLOR", (1, 0), (1, -1), colors.black),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.7 * cm))
        elements.append(Paragraph("Video History", styles["Heading2"]))
        elements.append(Spacer(1, 0.2 * cm))

        cols = ["title", "category", "views", "likes", "comments", "ctr_percent", "predicted_growth", "confidence"]
        display_df = df[cols].fillna("").astype(str)
        table_data = [["Title", "Category", "Views", "Likes", "Comments", "CTR %", "Growth", "Confidence %"]]
        for _, row in display_df.iterrows():
            title_text = row["title"][:45] + ("..." if len(row["title"]) > 45 else "")
            table_data.append([title_text, row["category"], row["views"], row["likes"],
                                row["comments"], row["ctr_percent"], row["predicted_growth"], row["confidence"]])

        history_table = Table(table_data, repeatRows=1, colWidths=[7*cm, 3*cm, 2.2*cm, 2.2*cm, 2.4*cm, 2*cm, 2.5*cm, 2.8*cm])
        history_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DC2626")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor("#f0f0f5")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(history_table)

        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()

    try:
        pdf_bytes = build_pdf(history, st.session_state.username)
        st.download_button(
            "Download PDF Report",
            data=pdf_bytes,
            file_name=f"youtube_growth_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf",
            type="primary",
            icon=":material/picture_as_pdf:",
            width="stretch",
        )
    except Exception as e:
        st.error(f"Could not generate PDF: {e}")

section_title("Preview", "Everything that will be included in your export.")
st.dataframe(
    history,
    width="stretch",
    hide_index=True,
    column_config={
        "confidence": st.column_config.ProgressColumn("confidence", format="%.1f%%", min_value=0, max_value=100),
    },
)
