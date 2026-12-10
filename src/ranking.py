"""Deterministic ranking shared by models and baseline methods."""
import numpy as np


def rank_tests(data, scores):
    scores = np.asarray(scores, dtype=float)
    if scores.shape != (len(data),) or not np.isfinite(scores).all():
        raise ValueError("Scores must contain one finite value per test")
    if data.duplicated(["Name", "Cycle"]).any():
        raise ValueError("Duplicate test-cycle pairs")
    ranked = data.copy()
    ranked["risk_score"] = scores
    ranked = ranked.sort_values(["Cycle", "risk_score", "Name"], ascending=[True, False, True])
    ranked["priority_rank"] = ranked.groupby("Cycle").cumcount() + 1
    return ranked.reset_index(drop=True)
