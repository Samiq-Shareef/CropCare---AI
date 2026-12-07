"""Matplotlib views for the session analytics."""

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from pandas import DataFrame

from history_analytics import MANUAL, MODEL, UNKNOWN

COLORS = {MODEL: "#097d57", MANUAL: "#a45212", UNKNOWN: "#64748b"}


def crop_activity_chart(counts: DataFrame, labels: dict[str, str]) -> Figure:
    """Draw stacked horizontal counts, omitting absent sources from the legend."""
    figure = Figure(figsize=(8, max(2.8, 1.6 + 0.48 * len(counts))), layout="constrained")
    axis = figure.subplots()
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#dce7e1", linewidth=0.8)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="y", length=0)
    axis.set_xlabel(labels["axis"])
    axis.xaxis.set_major_locator(MaxNLocator(integer=True))
    left = [0] * len(counts)
    for source, color in COLORS.items():
        values = counts[source]
        if values.any():
            axis.barh(counts.index, values, left=left, color=color, label=labels[source])
            left = [start + value for start, value in zip(left, values)]
    if axis.containers:
        axis.invert_yaxis()
        axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False)
    return figure
