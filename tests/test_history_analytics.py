"""Regression tests for the session-history analytics contract."""

import unittest

from history_analytics import MANUAL, MODEL, UNKNOWN, crop_counts, filter_history, history_frame, history_summary
from history_charts import crop_activity_chart


def record(crop, source, confidence):
    return {
        "AI crop prediction": crop,
        "AI condition prediction": "Healthy",
        "Displayed demo label": "Healthy",
        "Label source": source,
        "AI confidence": confidence,
    }


class HistoryAnalyticsTests(unittest.TestCase):
    def test_manual_labels_and_invalid_scores_do_not_enter_confidence_average(self):
        frame = history_frame([
            record("Tomato", MODEL, "80%"),
            record("Tomato", MODEL, "60%"),
            record("Corn", MANUAL, "100%"),
            record("Corn", MODEL, "NaN"),
            record("Corn", MODEL, "101%"),
        ])
        self.assertEqual(history_summary(frame), {
            "total": 5, "model": 4, "manual": 1, "mean_confidence": 70.0, "confidence_samples": 2,
        })
        self.assertTrue(frame.loc[frame["source"].eq(MANUAL), "model_confidence_pct"].isna().all())

    def test_filters_combine_and_preserve_the_original_rows(self):
        frame = history_frame([
            record("Tomato", MODEL, "80%"), record("Corn", MANUAL, "60%"),
        ])
        self.assertEqual(len(filter_history(frame, crop="Corn", source=MANUAL)), 1)
        self.assertTrue(filter_history(frame, crop="Corn", source=MODEL).empty)
        self.assertEqual(len(frame), 2)

    def test_empty_and_older_records_have_safe_defaults(self):
        self.assertIsNone(history_summary(history_frame([]))["mean_confidence"])
        self.assertTrue(crop_counts(history_frame([])).empty)
        frame = history_frame([{"AI crop prediction": "Apple"}])
        self.assertEqual(frame.loc[0, "source"], UNKNOWN)
        self.assertEqual(crop_counts(frame).loc["Apple", UNKNOWN], 1)

    def test_chart_matches_counts_and_has_integer_ticks(self):
        counts = crop_counts(history_frame([
            record("Tomato", MODEL, "90%"),
            record("Tomato", MANUAL, "90%"),
            record("Apple", MODEL, "80%"),
        ]))
        self.assertEqual(list(counts.index), ["Tomato", "Apple"])
        figure = crop_activity_chart(counts, {
            "axis": "Analyses", MODEL: "Model", MANUAL: "Manual", UNKNOWN: "Unknown",
        })
        axis = figure.axes[0]
        self.assertEqual([item.get_label() for item in axis.containers], ["Model", "Manual"])
        self.assertEqual([patch.get_width() for patch in axis.containers[0]], [1, 1])
        self.assertEqual([patch.get_width() for patch in axis.containers[1]], [1, 0])
        self.assertTrue(all(float(tick).is_integer() for tick in axis.get_xticks()))
