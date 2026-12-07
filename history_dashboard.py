"""Streamlit controls and views for the current session's analytics."""

from hashlib import sha256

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


KANNADA = {
    "Session analytics": "ಅಧಿವೇಶನದ ವಿಶ್ಲೇಷಣೆ",
    "Explore your analyses by predicted crop and displayed label source.": (
        "ಊಹಿಸಿದ ಬೆಳೆ ಮತ್ತು ತೋರಿಸಿದ ಫಲಿತಾಂಶದ ಮೂಲದ ಪ್ರಕಾರ ವಿಶ್ಲೇಷಣೆಗಳನ್ನು ನೋಡಿ."
    ),
    "Run a leaf analysis to see activity here.": "ಇಲ್ಲಿ ಚಟುವಟಿಕೆ ನೋಡಲು ಎಲೆಯನ್ನು ವಿಶ್ಲೇಷಿಸಿ.",
    "Predicted crop": "ಊಹಿಸಿದ ಬೆಳೆ",
    "All crops": "ಎಲ್ಲಾ ಬೆಳೆಗಳು",
    "Label source": "ಫಲಿತಾಂಶದ ಮೂಲ",
    "All sources": "ಎಲ್ಲಾ ಮೂಲಗಳು",
    MODEL: "AI ಮಾದರಿ",
    MANUAL: "ಕೈಯಾರೆ ಆಯ್ಕೆ",
    UNKNOWN: "ತಿಳಿದಿಲ್ಲ",
    "No analyses match these filters. Change either filter to see more results.": (
        "ಈ ಫಿಲ್ಟರ್‌ಗಳಿಗೆ ಹೊಂದುವ ವಿಶ್ಲೇಷಣೆಗಳಿಲ್ಲ. ಫಲಿತಾಂಶ ನೋಡಲು ಫಿಲ್ಟರ್ ಬದಲಿಸಿ."
    ),
    "Analyses": "ವಿಶ್ಲೇಷಣೆಗಳು",
    "AI labels": "AI ಫಲಿತಾಂಶಗಳು",
    "Manual labels": "ಕೈಯಾರೆ ಆಯ್ದ ಫಲಿತಾಂಶಗಳು",
    "Mean AI confidence": "ಸರಾಸರಿ AI ವಿಶ್ವಾಸ",
    "Average model confidence for AI-labelled records with a valid score.": (
        "ಮಾನ್ಯ ಅಂಕವಿರುವ AI ಫಲಿತಾಂಶಗಳ ಸರಾಸರಿ ವಿಶ್ವಾಸ."
    ),
    "Confidence samples: {valid} of {total} AI labels.": (
        "ವಿಶ್ವಾಸದ ಮಾದರಿಗಳು: {total} AI ಫಲಿತಾಂಶಗಳಲ್ಲಿ {valid}."
    ),
    "View chart data": "ಚಾರ್ಟ್‌ನ ದತ್ತಾಂಶವನ್ನು ನೋಡಿ",
    "Download filtered CSV": "ಫಿಲ್ಟರ್ ಮಾಡಿದ CSV ಅನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
    "Crop activity by label source": "ಫಲಿತಾಂಶದ ಮೂಲದ ಪ್ರಕಾರ ಬೆಳೆಯ ಚಟುವಟಿಕೆ",
}


def render_history_dashboard(records, *, is_kannada=False):
    """Render the analytics for the supplied session records."""
    def tr(text):
        return KANNADA.get(text, text) if is_kannada else text

    st.subheader(tr("Session analytics"), anchor="analytics")
    st.caption(tr("Explore your analyses by predicted crop and displayed label source."))
    frame = history_frame(records)
    if frame.empty:
        st.info(tr("Run a leaf analysis to see activity here."))
        return

    left, right = st.columns(2)
    crop = left.selectbox(
        tr("Predicted crop"),
        [None, *sorted(frame["crop"].unique())],
        format_func=lambda value: tr("All crops") if value is None else value,
        key="analytics_crop",
    )
    source = right.selectbox(
        tr("Label source"),
        [None, *[source for source in (MODEL, MANUAL, UNKNOWN) if source in set(frame["source"])]],
        format_func=lambda value: tr("All sources") if value is None else tr(value),
        key="analytics_source",
    )

    filtered = filter_history(frame, crop=crop, source=source)
    if filtered.empty:
        st.info(tr("No analyses match these filters. Change either filter to see more results."))
        return

    summary = history_summary(filtered)
    total, ai, manual, confidence = st.columns(4)
    total.metric(tr("Analyses"), summary["total"])
    ai.metric(tr("AI labels"), summary["model"])
    manual.metric(tr("Manual labels"), summary["manual"])
    score = summary["mean_confidence"]
    confidence.metric(
        tr("Mean AI confidence"),
        f"{score:.1f}%" if score is not None else "—",
        help=tr("Average model confidence for AI-labelled records with a valid score."),
    )
    st.caption(tr("Confidence samples: {valid} of {total} AI labels.").format(
        valid=summary["confidence_samples"], total=summary["model"]
    ))
    st.markdown(f"**{tr('Crop activity by label source')}**")
    counts = crop_counts(filtered)
    st.pyplot(crop_activity_chart(
        counts,
        {"axis": "Analyses", MODEL: "AI labels", MANUAL: "Manual labels", UNKNOWN: "Unknown"},
    ))
    with st.expander(tr("View chart data")):
        table = counts.rename(columns={
            MODEL: tr("AI labels"),
            MANUAL: tr("Manual labels"),
            UNKNOWN: tr(UNKNOWN),
        }).rename_axis(tr("Predicted crop")).reset_index()
        st.dataframe(table, hide_index=True, use_container_width=True)
    csv = filtered.to_csv(index=False).encode("utf-8")
    export_id = sha256(csv).hexdigest()
    st.download_button(
        tr("Download filtered CSV"),
        csv,
        file_name="cropcare-session-analytics.csv",
        mime="text/csv",
        key=f"analytics_download_{export_id}",
    )
