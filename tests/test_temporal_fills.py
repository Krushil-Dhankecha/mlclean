import json

import numpy as np
import pandas as pd
import pytest

from mlclean import CleaningPipeline, audit
from mlclean.cleaning import CleaningStep


@pytest.mark.parametrize(
    "values",
    [
        pd.date_range("2024-01-01", periods=100),
        pd.date_range("2024-01-01", periods=100, tz="Asia/Kolkata"),
        pd.timedelta_range("-1 day", periods=100, freq="h"),
        pd.period_range("2024-01", periods=100, freq="M"),
    ],
)
def test_temporal_fill_round_trips(values, tmp_path):
    df = pd.DataFrame({"when": values, "amount": np.arange(100), "label": [0, 1] * 50})
    df.loc[5:9, "when"] = pd.NaT
    cleaned, pipeline = audit(df, target="label").clean(strategy="balanced")
    assert not cleaned["when"].isna().any()
    path = tmp_path / "steps.json"
    text = pipeline.to_json(path)
    for source in (text, path):
        restored = CleaningPipeline.from_json(source)
        pd.testing.assert_frame_equal(restored.apply(df.copy()), cleaned)
        fill = next(
            s.params["values"]["when"] for s in restored.steps if "when" in s.columns
        )
        assert fill == values[0]
        if isinstance(fill, pd.Timestamp):
            assert fill.tzinfo == values[0].tzinfo


def pipeline_with(values):
    return CleaningPipeline(
        [CleaningStep("impute", "missing", list(values), {"values": values})]
    )


def test_plain_fills_keep_existing_json():
    values = {"n": 4.5, "category": "2024-01-01"}
    expected = {
        "version": "0.1.0",
        "steps": [
            {
                "step": "impute",
                "reason": "missing",
                "columns": list(values),
                "params": {"values": values},
            }
        ],
    }
    assert pipeline_with(values).to_json() == json.dumps(expected, indent=2)


def test_unsupported_fill_names_column():
    with pytest.raises(TypeError, match="signup"):
        pipeline_with({"signup": object()}).to_json()


def test_numpy_temporal_fills():
    values = {"time": np.datetime64("2024-01-01"), "duration": np.timedelta64(10, "ns")}
    restored = CleaningPipeline.from_json(pipeline_with(values).to_json())
    assert restored.steps[0].params["values"] == {
        "time": pd.Timestamp("2024-01-01"),
        "duration": pd.Timedelta(10, unit="ns"),
    }
