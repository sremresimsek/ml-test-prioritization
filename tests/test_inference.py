import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.config import SELECTED_FEATURES
from src.features import build_training_features
from src.model import save_model_bundle, load_model_bundle, predict_scores
from src.predict import prioritize_tests
from src.ranking import rank_tests
from src.train import fit_frozen_model, mean_recall_at_20


@pytest.fixture
def history():
    return pd.DataFrame({
        "Id": list(range(1, 9)),
        "Name": [10, 20, 10, 20, 10, 20, 10, 20],
        "Cycle": [1, 1, 2, 2, 3, 3, 4, 4],
        "Verdict": [1, 0, 1, 0, 0, 1, 1, 0],
    })


def test_rank_ties_and_cycle_reset():
    data = pd.DataFrame({"Name": [20, 10, 20, 10], "Cycle": [1, 1, 2, 2]})
    ranked = rank_tests(data, [0.5, 0.5, 0.8, 0.3])
    assert ranked["Name"].tolist() == [10, 20, 20, 10]
    assert ranked["priority_rank"].tolist() == [1, 2, 1, 2]
    with pytest.raises(ValueError):
        rank_tests(data, [1, 2])


def test_baselines_without_model(history):
    candidates = pd.DataFrame({"Name": [99, 20, 10], "Cycle": [282] * 3})
    for method in ["Historical Failure Rate", "Last Failure First"]:
        result = prioritize_tests(history, candidates, method)
        assert result["Name"].tolist() == [10, 20, 99]
        assert result["priority_rank"].tolist() == [1, 2, 3]
        assert "Verdict" not in result.columns
        assert result.loc[result["Name"] == 99, "risk_score"].iloc[0] == 0


def test_invalid_candidates_and_method(history):
    candidates = pd.DataFrame({"Name": [10], "Cycle": [282]})
    with pytest.raises(ValueError):
        prioritize_tests(history, candidates.assign(Verdict=1), "Historical Failure Rate")
    with pytest.raises(ValueError):
        prioritize_tests(history, candidates, "unknown")
    with pytest.raises(ValueError):
        prioritize_tests(history, candidates.assign(Cycle=5), "XGBoost")


def test_serialization_and_inference(history, tmp_path):
    train = build_training_features(history)
    model = fit_frozen_model(train)
    path = save_model_bundle(model, {}, len(train), tmp_path / "model.joblib")
    bundle = load_model_bundle(path)
    assert bundle["metadata"]["features"] == SELECTED_FEATURES
    np.testing.assert_allclose(predict_scores(model, train), predict_scores(bundle["model"], train), rtol=0, atol=1e-10)
    candidates = pd.DataFrame({"Name": [20, 99, 10], "Cycle": [282] * 3})
    result = prioritize_tests(history, candidates, bundle=bundle)
    repeated = prioritize_tests(history, candidates.iloc[::-1], bundle=bundle)
    assert_frame_equal(result, repeated)
    assert set(result["Name"]) == {10, 20, 99}
    assert result["risk_score"].between(0, 1).all()
    assert result["priority_rank"].tolist() == [1, 2, 3]
    assert "Verdict" not in result.columns


def test_training_boundary(history):
    train = build_training_features(history)
    with pytest.raises(ValueError):
        fit_frozen_model(train.assign(Cycle=282))


def test_recall_metric():
    data = pd.DataFrame({"Cycle": [1]*5 + [2]*2, "Verdict": [1, 0, 1, 0, 0, 0, 0]})
    assert mean_recall_at_20(data) == 0.5
