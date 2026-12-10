"""Reproduce the frozen candidate on ABB training/validation only."""
import math

import numpy as np
from sklearn.metrics import average_precision_score

from .config import RAW_PATH, SELECTED_FEATURES, TARGET, TRAIN_END, VALIDATION_END
from .data import load_history
from .features import build_training_features
from .model import create_model, predict_scores, save_model_bundle, load_model_bundle
from .ranking import rank_tests


def mean_recall_at_20(ranked):
    recalls = []
    for _, group in ranked.groupby("Cycle"):
        failures = group[TARGET].sum()
        if failures:
            cutoff = math.ceil(len(group) * 0.20)
            recalls.append(group.head(cutoff)[TARGET].sum() / failures)
    if not recalls:
        raise ValueError("No failure-containing cycles to evaluate")
    return float(np.mean(recalls))


def fit_frozen_model(train_df):
    if train_df.empty or (train_df["Cycle"] > TRAIN_END).any():
        raise ValueError("Training must contain only cycles up to the frozen train boundary")
    if set(train_df[TARGET]) != {0, 1}:
        raise ValueError("Training requires both target classes")
    model = create_model()
    model.fit(train_df[SELECTED_FEATURES], train_df[TARGET])
    return model


def main():
    raw = load_history(RAW_PATH)
    # Test-period outcomes are never used for training or validation.
    features = build_training_features(raw.loc[raw["Cycle"] <= VALIDATION_END])
    train = features.loc[features["Cycle"] <= TRAIN_END]
    val = features.loc[features["Cycle"].between(TRAIN_END + 1, VALIDATION_END)]
    if len(train) != 12606 or len(val) != 4751:
        raise ValueError("Unexpected ABB train/validation row counts")
    model = fit_frozen_model(train)
    scores = predict_scores(model, val)
    metrics = {
        "average_precision": float(average_precision_score(val[TARGET], scores)),
        "mean_recall_at_20": mean_recall_at_20(rank_tests(val, scores)),
    }
    print(f"Train rows: {len(train)} | Validation rows: {len(val)}")
    print(f"Validation AP: {metrics['average_precision']:.6f}")
    print(f"Validation Recall@20%: {metrics['mean_recall_at_20']:.6f}")
    if not np.allclose(
        [metrics["average_precision"], metrics["mean_recall_at_20"]],
        [0.6483340170011392, 0.626904914616072], rtol=0, atol=1e-6,
    ):
        raise ValueError("Validation results differ from the frozen notebook experiment; check environment/data")
    print("Validation reproduction passed.")
    path = save_model_bundle(model, metrics, len(train))
    loaded = load_model_bundle(path)
    np.testing.assert_allclose(scores, predict_scores(loaded["model"], val), rtol=0, atol=1e-10)
    print("Model serialization parity passed.")
    print("Saved:", path)


if __name__ == "__main__":
    main()
