"""Matplotlib views for the session analytics."""

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from pandas import DataFrame

from history_analytics import MANUAL, MODEL, UNKNOWN

COLORS = {MODEL: "#32c88c", MANUAL: "#f4b765", UNKNOWN: "#a5b4bd"}
PANEL = "#142a21"
TEXT = "#f6f1e4"


def crop_activity_chart(counts: DataFrame, labels: dict[str, str]) -> Figure:
    """Draw stacked horizontal counts, omitting absent sources from the legend."""
    figure = Figure(
        figsize=(8, max(2.1, 1.4 + 0.42 * len(counts))),
        facecolor=PANEL,
        layout="constrained",
    )
    figure.get_layout_engine().set(w_pad=0.16, h_pad=0.12)
    axis = figure.subplots()
    axis.set_facecolor(PANEL)
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#385147", linewidth=0.8)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color("#739186")
    axis.tick_params(colors=TEXT)
    axis.tick_params(axis="y", length=0)
    axis.set_xlabel(labels["axis"], color=TEXT)
    axis.xaxis.set_major_locator(MaxNLocator(integer=True))
    left = [0] * len(counts)
    for source, color in COLORS.items():
        values = counts[source]
        if values.any():
            axis.barh(counts.index, values, left=left, height=0.48, color=color, label=labels[source])
            left = [start + value for start, value in zip(left, values)]
    if axis.containers:
        axis.invert_yaxis()
        axis.legend(
            loc="lower center", bbox_to_anchor=(0.5, 1),
            ncols=len(axis.containers), labelcolor=TEXT, frameon=False,
        )
    return figure
