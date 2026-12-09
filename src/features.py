import pandas as pd

from .config import FEATURE_COLUMNS
from .data import validate_history, validate_candidates


def history_features(history, previous_cycle, current_cycle):
    """Calculate the nine features from completed executions only."""
    count = len(history)
    failures = sum(history)

    streak = 0
    for verdict in reversed(history):
        if verdict == 0:
            break
        streak += 1

    last_5 = history[-5:]
    last_10 = history[-10:]

    return {
        "history_count": count,
        "failure_count": failures,
        "failure_rate": failures / count if count else 0.0,
        "has_history": int(count > 0),
        "last_verdict_result": history[-1] if count else 0,
        "failure_rate_last_5": sum(last_5) / len(last_5) if count else 0.0,
        "failure_rate_last_10": sum(last_10) / len(last_10) if count else 0.0,
        "failure_streak": streak,
        "cycles_since_last_run": current_cycle - previous_cycle if count else 0,
    }


def build_training_features(raw):
    """One target per test/cycle; all completed executions update history."""
    raw = validate_history(raw)
    if raw.empty:
        raise ValueError("Training history is empty")
    if set(FEATURE_COLUMNS).intersection(raw.columns):
        raise ValueError("Expected raw records, not engineered features")

    rows = []
    for name, test in raw.groupby("Name", sort=False):
        history = []
        previous_cycle = None

        for cycle, group in test.groupby("Cycle", sort=False):
            # Smallest execution Id is the target for this cycle.
            row = group.iloc[0].to_dict()
            row.update(history_features(history, previous_cycle, cycle))
            rows.append(row)

            # Only after creating the row do we reveal this cycle's outcomes.
            history.extend(group["Verdict"].tolist())
            previous_cycle = cycle

    result = pd.DataFrame(rows)
    return result.sort_values(["Cycle", "Id"]).reset_index(drop=True)


def build_next_cycle_features(raw_history, candidates):
    """Scoreable features for a future cycle, without its outcomes."""
    history = validate_history(raw_history)
    candidates = validate_candidates(candidates, history)
    grouped = {name: group for name, group in history.groupby("Name")}
    rows = []

    for row in candidates.to_dict("records"):
        test_history = grouped.get(row["Name"])
        if test_history is None:
            verdicts, previous_cycle = [], None
        else:
            verdicts = test_history["Verdict"].tolist()
            previous_cycle = test_history["Cycle"].iloc[-1]

        row.update(history_features(verdicts, previous_cycle, row["Cycle"]))
        rows.append(row)

    return pd.DataFrame(rows)
