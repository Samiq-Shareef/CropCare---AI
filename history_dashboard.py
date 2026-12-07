"""Streamlit controls and views for the current session's analytics."""

import streamlit as st

from history_analytics import (
    MANUAL,
    MODEL,
    UNKNOWN,
    crop_counts,
    filter_history,
    history_frame,
    history_summary,
)
from history_charts import crop_activity_chart


def render_history_dashboard(records):
    """Render the analytics for the supplied session records."""
    st.subheader("Session analytics", anchor="analytics")
    st.caption("Explore your analyses by predicted crop and displayed label source.")
    frame = history_frame(records)
    if frame.empty:
        st.info("Run a leaf analysis to see activity here.")
        return

    left, right = st.columns(2)
    crop = left.selectbox(
        "Predicted crop",
        [None, *sorted(frame["crop"].unique())],
        format_func=lambda value: "All crops" if value is None else value,
        key="analytics_crop",
    )
    source = right.selectbox(
        "Label source",
        [None, *[source for source in (MODEL, MANUAL, UNKNOWN) if source in set(frame["source"])]],
        format_func=lambda value: "All sources" if value is None else value,
        key="analytics_source",
    )

    filtered = filter_history(frame, crop=crop, source=source)
    if filtered.empty:
        st.info("No analyses match these filters. Change either filter to see more results.")
        return

    summary = history_summary(filtered)
    total, ai, manual, confidence = st.columns(4)
    total.metric("Analyses", summary["total"])
    ai.metric("AI labels", summary["model"])
    manual.metric("Manual labels", summary["manual"])
    score = summary["mean_confidence"]
    confidence.metric(
        "Mean AI confidence",
        f"{score:.1f}%" if score is not None else "—",
        help="Average model confidence for AI-labelled records with a valid score.",
    )
    st.caption(f"Confidence samples: {summary['confidence_samples']} of {summary['model']} AI labels.")
    st.pyplot(crop_activity_chart(
        crop_counts(filtered),
        {"axis": "Analyses", MODEL: "AI labels", MANUAL: "Manual labels", UNKNOWN: "Unknown"},
    ))
