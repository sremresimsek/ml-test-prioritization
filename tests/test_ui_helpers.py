import pandas as pd
import pytest

from src.ui_helpers import read_inputs, read_demo_inputs, load_experiment_metrics
from src.predict import prioritize_tests

HISTORY = b"Id;Name;Cycle;Verdict\n1;10;280;1\n2;20;280;0\n3;10;281;0\n"
CANDIDATES = b"Name,Cycle\n10,282\n20,282\n99,282\n"


def test_csv_upload_baseline():
    history, candidates = read_inputs(HISTORY, CANDIDATES)
    ranked = prioritize_tests(history, candidates, "Historical Failure Rate")
    assert ranked["Name"].tolist() == [10, 20, 99]
    assert ranked["risk_score"].tolist() == [0.5, 0, 0]
    assert "Verdict" not in ranked.columns


def test_invalid_uploads():
    with pytest.raises(ValueError):
        read_inputs(HISTORY, b"Name,Cycle,Verdict\n10,282,1\n")
    with pytest.raises(ValueError):
        read_inputs(HISTORY, b"Name,Cycle\n10,281\n")
    with pytest.raises(ValueError):
        read_inputs(b"Id,Name,Cycle,Verdict\n1,10,280,1", CANDIDATES)


def test_demo_file_contract(tmp_path):
    (tmp_path / "demo_history.csv").write_bytes(HISTORY)
    (tmp_path / "demo_candidates.csv").write_bytes(CANDIDATES)
    assert read_demo_inputs(tmp_path) == (HISTORY, CANDIDATES)


def test_recorded_results_schema(tmp_path):
    methods = ["Oracle", "Random Forest", "Logistic Regression", "LightGBM", "XGBoost",
               "Historical Failure Rate", "Last Failure First", "Random Prioritization"]
    data = pd.DataFrame({
        "Method": methods, "Recall@10%": [0.4]*8, "Recall@20%": [0.8]*8,
        "Recall@30%": [0.9]*8, "Mean First Failure Rank": [2]*8,
        "Mean Normalized Rank (%)": [5]*8, "Detected Failures": [120]*8,
        "Micro Recall@20%": [0.5]*8, "Extra Detected vs Historical": [0]*8,
        "Estimated Time to First Failure (%)": [None]+[15]*7,
    })
    path = tmp_path / "metrics.csv"
    data.to_csv(path, index=False)
    assert len(load_experiment_metrics(path)) == 8
    data.loc[1, "Recall@20%"] = 1.2
    data.to_csv(path, index=False)
    with pytest.raises(ValueError):
        load_experiment_metrics(path)
