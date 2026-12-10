"""Replay cycle 282 with an outcome-free candidate list."""
import numpy as np
from pandas.testing import assert_frame_equal

from .config import RAW_PATH, ROOT
from .data import load_history
from .features import build_training_features
from .model import load_model_bundle, predict_scores
from .predict import METHODS, prioritize_tests
from .ranking import rank_tests


def main():
    raw = load_history(RAW_PATH)
    cycle = 282
    history = raw.loc[raw["Cycle"] < cycle].copy()
    # Retrospective candidate membership comes from the recorded cycle, not its outcomes.
    candidates = raw.loc[raw["Cycle"] == cycle, ["Name", "Cycle"]].drop_duplicates()
    bundle = load_model_bundle()
    out_dir = ROOT / "data/processed"
    out_dir.mkdir(parents=True, exist_ok=True)
    history.to_csv(out_dir / "demo_history.csv", sep=";", index=False)
    candidates.to_csv(out_dir / "demo_candidates.csv", index=False)
    for method, filename in zip(METHODS, ["xgboost", "historical", "last_failure"]):
        result = prioritize_tests(history, candidates, method, bundle=bundle)
        assert len(result) == len(candidates) == 80
        assert "Verdict" not in result.columns
        result.to_csv(out_dir / f"demo_{filename}_ranked.csv", index=False)
        print(f"\n{method}:\n{result.head(5).to_string(index=False)}")
        if method == "XGBoost":
            # Independent offline feature construction for parity only; no fit and no label-based ranking.
            offline = build_training_features(raw.loc[raw["Cycle"] <= cycle])
            offline = offline.loc[offline["Cycle"] == cycle]
            expected = rank_tests(offline, predict_scores(bundle["model"], offline))
            cols = ["Name", "Cycle", "priority_rank"]
            assert_frame_equal(result[cols], expected[cols], check_dtype=False)
            np.testing.assert_allclose(result["risk_score"], expected["risk_score"], rtol=0, atol=1e-10)
            assert result["Name"].head(4).tolist() == [120375, 112478, 112479, 131226]
            print("Cycle 282 inference parity passed.")
    print("Demo CSVs saved in:", out_dir)


if __name__ == "__main__":
    main()
