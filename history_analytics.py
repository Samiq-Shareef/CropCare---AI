"""Convert the existing session log into a consistent analytics table."""

from collections.abc import Iterable, Mapping

import numpy as np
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


def filter_history(
    frame: pd.DataFrame, *, crop: str | None = None, source: str | None = None
) -> pd.DataFrame:
    """Filter by the model's predicted crop and the displayed label source."""
    mask = pd.Series(True, index=frame.index)
    if crop is not None:
        mask &= frame["crop"].eq(crop)
    if source is not None:
        mask &= frame["source"].eq(source)
    return frame.loc[mask]


def history_summary(frame: pd.DataFrame) -> dict:
    """Summarize filtered rows, with confidence measured from AI labels only."""
    counts = frame["source"].value_counts()
    scores = frame.loc[frame["source"].eq(MODEL), "model_confidence_pct"]
    samples = scores.to_numpy(dtype=float, na_value=np.nan)
    samples = samples[np.isfinite(samples)]
    return {
        "total": len(frame),
        "model": int(counts.get(MODEL, 0)),
        "manual": int(counts.get(MANUAL, 0)),
        "mean_confidence": float(np.mean(samples)) if samples.size else None,
        "confidence_samples": int(samples.size),
    }


def crop_counts(frame: pd.DataFrame) -> pd.DataFrame:
    """Count label sources for each predicted crop in descending total order."""
    counts = pd.crosstab(frame["crop"], frame["source"])
    counts = counts.reindex(columns=[MODEL, MANUAL, UNKNOWN], fill_value=0)
    order = counts.sum(axis=1).sort_values(ascending=False, kind="stable").index
    return counts.loc[order]
