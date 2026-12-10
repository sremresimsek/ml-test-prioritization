"""Same-cycle comparisons using identical history and candidates for each method."""
import pandas as pd

from .predict import METHODS, prioritize_tests
from .replay import evaluate_replay

BASELINES = ("Historical Failure Rate", "Last Failure First")
COMPARE_ALL = "Compare All Methods"
COMPARE_BASELINES = "Compare Both Baselines"


def methods_for(selection):
    if selection == COMPARE_ALL:
        return METHODS
    if selection == COMPARE_BASELINES:
        return BASELINES
    if selection in METHODS:
        return (selection,)
    raise ValueError(f"Unknown method selection: {selection}")


def compare_methods(history, candidates, methods=METHODS, *, bundle=None, labels=None):
    """Rank first, then optionally evaluate; never pass labels into inference."""
    methods = tuple(methods)
    if not methods or len(set(methods)) != len(methods) or any(m not in METHODS for m in methods):
        raise ValueError("Choose unique supported methods.")
    rankings = {m: prioritize_tests(history, candidates, m, bundle=bundle)
                for m in methods}
    # Compare aligned test identities, not row positions or incompatible risk scores.
    rank_table = pd.concat([
        r.set_index(["Name", "Cycle"])["priority_rank"].rename(m)
        for m, r in rankings.items()
    ], axis=1).reset_index()
    if rank_table.isna().any().any() or len(rank_table) != len(candidates):
        raise ValueError("Methods must preserve identical candidates.")
    rank_table = rank_table.sort_values(["Cycle", methods[0], "Name"]).reset_index(drop=True)
    summary = None
    evaluated = {}
    if labels is not None:
        rows = []
        for m, ranked in rankings.items():
            metrics, evaluated[m] = evaluate_replay(ranked, labels)
            upper = min(metrics["cutoff"], metrics["failures"])
            rows.append({"Method": m, "Tests": len(ranked), "First 20%": metrics["cutoff"],
                         "Observed failures": metrics["failures"], "Detected": metrics["detected"],
                         "Recall@20%": metrics["recall"], "First failure rank": metrics["first_failure"],
                         "Oracle Recall@20%": upper / metrics["failures"] if metrics["failures"] else None})
        summary = pd.DataFrame(rows)
    return rankings, rank_table, summary, evaluated
