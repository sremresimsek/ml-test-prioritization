import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.config import FEATURE_COLUMNS
from src.data import validate_history
from src.features import build_training_features, build_next_cycle_features


def sample_history():
    return pd.DataFrame({
        "Id": [1, 2, 3, 4, 5, 6],
        "Name": [10, 10, 20, 10, 10, 10],
        "Cycle": [1, 1, 1, 3, 3, 5],
        "Verdict": [0, 1, 1, 1, 0, 1],
    })


def test_prior_cycles_and_repeated_executions():
    result = build_training_features(sample_history())
    assert len(result) == 4
    row = result.query("Name == 10 and Cycle == 3").iloc[0]
    assert row["Id"] == 4
    assert row["Verdict"] == 1
    assert row["history_count"] == 2
    assert row["failure_count"] == 1
    assert row["failure_rate"] == 0.5
    assert row["last_verdict_result"] == 1
    assert row["failure_rate_last_5"] == 0.5
    assert row["failure_rate_last_10"] == 0.5
    assert row["failure_streak"] == 1
    assert row["cycles_since_last_run"] == 2
    later = result.query("Name == 10 and Cycle == 5").iloc[0]
    assert later["history_count"] == 4
    assert later["failure_count"] == 2
    assert later["last_verdict_result"] == 0
    assert later["failure_streak"] == 0


def test_current_and_future_labels_do_not_change_past_features():
    raw = sample_history()
    modified = raw.copy()
    mask = modified["Cycle"] >= 3
    modified.loc[mask, "Verdict"] = 1 - modified.loc[mask, "Verdict"]
    columns = ["Name", "Cycle"] + FEATURE_COLUMNS
    original = build_training_features(raw).query("Cycle <= 3")[columns]
    changed = build_training_features(modified).query("Cycle <= 3")[columns]
    assert_frame_equal(original, changed)


def test_future_features_match_offline_and_unseen_test():
    raw = sample_history()
    candidates = pd.DataFrame({"Name": [10, 99], "Cycle": [5, 5]})
    actual = build_next_cycle_features(raw.query("Cycle < 5"), candidates)
    columns = ["Name", "Cycle"] + FEATURE_COLUMNS
    expected = build_training_features(raw).query("Cycle == 5")[columns]
    assert_frame_equal(
        actual.query("Name == 10")[columns].reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=False,
    )
    assert (actual.query("Name == 99")[FEATURE_COLUMNS] == 0).all().all()
    assert "Verdict" not in actual.columns


def test_input_order_does_not_change_features():
    raw = sample_history()
    assert_frame_equal(build_training_features(raw), build_training_features(raw.sample(frac=1, random_state=42)))


def test_invalid_history_rejected():
    raw = sample_history()
    with pytest.raises(ValueError):
        validate_history(pd.concat([raw, raw]))
    with pytest.raises(ValueError):
        validate_history(raw.assign(Verdict=2))
    with pytest.raises(ValueError):
        validate_history(raw.assign(Cycle=1.5))


def test_invalid_candidates_rejected():
    raw = sample_history()
    with pytest.raises(ValueError):
        build_next_cycle_features(raw, pd.DataFrame({"Name": [10], "Cycle": [5]}))
    with pytest.raises(ValueError):
        build_next_cycle_features(raw, pd.DataFrame({"Name": [10], "Cycle": [6], "Verdict": [1]}))
    with pytest.raises(ValueError):
        build_next_cycle_features(raw, pd.DataFrame({"Name": [10, 10], "Cycle": [6, 6]}))
