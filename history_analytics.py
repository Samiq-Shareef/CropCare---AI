"""Convert the existing session log into a consistent analytics table."""

from collections.abc import Iterable, Mapping

import pandas as pd

MODEL = "AI model"
MANUAL = "Manual verification"
UNKNOWN = "Unknown"
COLUMNS = ("crop", "condition", "displayed_label", "source", "model_confidence_pct")


def _confidence(value):
    """Read percentages written by the current session history."""
    try:
        score = float(str(value).strip().removesuffix("%"))
    except (TypeError, ValueError):
        return None
    return score if 0 <= score <= 100 else None


def history_frame(records: Iterable[Mapping]) -> pd.DataFrame:
    """Return analysis metadata without copying images or thumbnails."""
    rows = []
    for record in records:
        source = record.get("Label source")
        rows.append({
            "crop": record.get("AI crop prediction") or UNKNOWN,
            "condition": record.get("AI condition prediction") or UNKNOWN,
            "displayed_label": record.get("Displayed demo label") or UNKNOWN,
            "source": source if source in (MODEL, MANUAL) else UNKNOWN,
            "model_confidence_pct": (
                _confidence(record.get("AI confidence")) if source == MODEL else None
            ),
        })
    frame = pd.DataFrame.from_records(rows, columns=COLUMNS)
    frame["model_confidence_pct"] = pd.to_numeric(frame["model_confidence_pct"])
    return frame
