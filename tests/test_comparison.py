import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.comparison import BASELINES, COMPARE_ALL, COMPARE_BASELINES, compare_methods, methods_for
from src.features import build_training_features
from src.predict import METHODS
from src.replay import split_replay, synthetic_history
from src.train import fit_frozen_model


def test_method_selection():
    assert methods_for(COMPARE_ALL) == METHODS
    assert methods_for(COMPARE_BASELINES) == BASELINES
    assert methods_for("XGBoost") == ("XGBoost",)
    with pytest.raises(ValueError):
        methods_for("invalid")


def test_replay_comparison_preserves_candidates_and_metrics():
    past, candidates, labels = split_replay(synthetic_history(), 282)
    rankings, aligned, summary, evaluated = compare_methods(past, candidates, BASELINES, labels=labels)
    assert list(rankings) == list(BASELINES)
    assert len(aligned) == 4
    assert set(aligned.Name) == set(candidates.Name)
    assert summary["Observed failures"].eq(1).all()
    assert summary["Oracle Recall@20%"].eq(1).all()
    assert summary.loc[summary.Method == BASELINES[0], "Recall@20%"].item() == 1
    for method in BASELINES:
        rank_by_name = rankings[method].set_index("Name").priority_rank
        assert aligned.set_index("Name")[method].to_dict() == rank_by_name.to_dict()
        assert "Verdict" not in rankings[method] and "Verdict" in evaluated[method]


def test_custom_comparison_has_no_observed_metrics():
    past, candidates, _ = split_replay(synthetic_history(), 282)
    rankings, aligned, summary, evaluated = compare_methods(past, candidates, BASELINES)
    assert summary is None and evaluated == {}
    assert "Verdict" not in aligned
    assert all("Verdict" not in r for r in rankings.values())


def test_no_failure_comparison_and_label_independence():
    past, candidates, labels = split_replay(synthetic_history(), 282)
    original = compare_methods(past, candidates, BASELINES, labels=labels)
    changed = compare_methods(past, candidates, BASELINES, labels=labels.assign(Verdict=0))
    for method in BASELINES:
        assert_frame_equal(original[0][method], changed[0][method])
    assert_frame_equal(original[1], changed[1])
    assert changed[2][["Recall@20%", "First failure rank", "Oracle Recall@20%"]].isna().all().all()
    assert changed[2]["Detected"].eq(0).all()


def test_all_three_methods_with_synthetic_model():
    # Small stand-in model only for integration testing, not the ABB experiment.
    raw = synthetic_history()
    train = build_training_features(raw.assign(Cycle=raw.Cycle-279))
    bundle = {"model": fit_frozen_model(train)}
    past, candidates, labels = split_replay(raw, 282)
    rankings, aligned, summary, evaluated = compare_methods(past, candidates, METHODS, bundle=bundle, labels=labels)
    assert list(rankings) == list(METHODS) and len(summary) == 3
    assert len(aligned) == len(candidates) == 4
    for method, ranked in rankings.items():
        assert sorted(ranked.priority_rank) == [1, 2, 3, 4]
        assert set(ranked.Name) == set(candidates.Name)
        assert ranked.risk_score.between(0, 1).all()
        assert "Verdict" not in ranked and "Verdict" in evaluated[method]
    assert (summary["Recall@20%"] <= summary["Oracle Recall@20%"]).all()


def test_reject_duplicate_methods_and_mismatched_labels():
    past, candidates, labels = split_replay(synthetic_history(), 282)
    with pytest.raises(ValueError):
        compare_methods(past, candidates, (BASELINES[0], BASELINES[0]))
    with pytest.raises(ValueError):
        compare_methods(past, candidates, BASELINES, labels=labels.iloc[:-1])
