"""Rank a single future cycle from completed history and outcome-free candidates."""
import argparse
from pathlib import Path

import pandas as pd

from .config import ROOT, TRAIN_END
from .data import load_history
from .features import build_next_cycle_features
from .model import MODEL_PATH, load_model_bundle, predict_scores
from .ranking import rank_tests

METHODS = ("XGBoost", "Historical Failure Rate", "Last Failure First")


def prioritize_tests(history, candidates, method="XGBoost", bundle=None):
    if method not in METHODS:
        raise ValueError(f"Unknown method: {method}")
    features = build_next_cycle_features(history, candidates)
    if method == "XGBoost":
        if features["Cycle"].iloc[0] <= TRAIN_END:
            raise ValueError("Candidate cycle must be after model training period")
        if bundle is None:
            bundle = load_model_bundle()
        scores = predict_scores(bundle["model"], features)
    elif method == "Historical Failure Rate":
        scores = features["failure_rate"].to_numpy()
    else:
        scores = features["last_verdict_result"].to_numpy()
    ranked = rank_tests(features, scores)
    ranked["method"] = method
    return ranked[["Name", "Cycle", "risk_score", "priority_rank", "method"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", required=True, help="Semicolon-separated completed records")
    parser.add_argument("--candidates", required=True, help="Comma-separated Name,Cycle CSV")
    parser.add_argument("--method", choices=METHODS, default="XGBoost")
    parser.add_argument("--output", type=Path, default=ROOT / "data/processed/ranked_tests.csv")
    args = parser.parse_args()
    history = load_history(args.history)
    candidates = pd.read_csv(args.candidates)
    result = prioritize_tests(history, candidates, args.method)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)
    print(result.head(10).to_string(index=False))
    print("Saved:", args.output)


if __name__ == "__main__":
    main()
