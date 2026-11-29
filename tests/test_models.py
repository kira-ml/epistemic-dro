from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from epistemic_dro.models import bootstrap_date_sample, predict_ensemble


def test_bootstrap_date_sample_preserves_duplicate_dates() -> None:
    dates = pd.date_range("2020-01-31", periods=3, freq="ME")
    index = pd.MultiIndex.from_product([dates, ["A", "B"]], names=["date", "ticker"])
    frame = pd.DataFrame({"x": np.arange(6.0)}, index=index)

    sample = bootstrap_date_sample(frame, [dates[0], dates[0], dates[2]])

    assert len(sample) == 6
    assert sample["x"].tolist() == [0.0, 1.0, 0.0, 1.0, 4.0, 5.0]


def test_bootstrap_date_sample_rejects_a_flat_index() -> None:
    with pytest.raises(ValueError, match="indexed by"):
        bootstrap_date_sample(
            pd.DataFrame({"x": [1.0]}),
            [pd.Timestamp("2020-01-31")],
        )


def test_predict_ensemble_mean_and_sigma() -> None:
    predictions = np.array(
        [
            [0.01, 0.02],
            [0.03, 0.04],
            [0.05, 0.06],
        ]
    )
    result = predict_ensemble(predictions, pd.Index(["A", "B"]))
    assert result.mean["A"] == pytest.approx(0.03)
    assert result.sigma["A"] == pytest.approx(np.std([0.01, 0.03, 0.05], ddof=1))
    assert result.n_models == 3


def test_predict_ensemble_rejects_single_model() -> None:
    with pytest.raises(ValueError, match="at least two"):
        predict_ensemble(np.array([[0.01, 0.02]]), pd.Index(["A", "B"]))


def test_predict_ensemble_rejects_shape_mismatch() -> None:
    with pytest.raises(ValueError, match="columns"):
        predict_ensemble(np.zeros((3, 2)), pd.Index(["A", "B", "C"]))
