"""Retrospective replay and trusted ABB demo preparation (no Streamlit dependency)."""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
import math

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from .config import RAW_PATH, TRAIN_END, VALIDATION_END
from .data import validate_history, validate_candidates
from .features import build_training_features
from .model import predict_scores
from .train import fit_frozen_model, mean_recall_at_20
from .ranking import rank_tests

SOURCE_URL = "https://raw.githubusercontent.com/yourkevin/atcs-data/958a7b0a5b50f2ded58c97a7ccf705ee25cd8f6a/paintcontrol.csv"
SOURCE_PAGE = "https://github.com/yourkevin/atcs-data"
MAX_BYTES = 20 * 1024 * 1024
HISTORY_COLUMNS = ["Id", "Name", "Cycle", "Verdict"]
CANDIDATE_COLUMNS = ["Name", "Cycle"]


def parse_csv(content, required):
    """Accept comma or semicolon CSV with an explicit required schema."""
    if not content or len(content) > MAX_BYTES:
        raise ValueError("CSV must be nonempty and at most 20 MiB.")
    for sep in (";", ","):
        try:
            frame = pd.read_csv(BytesIO(content), sep=sep, encoding="utf-8-sig")
        except pd.errors.ParserError:
            continue
        if set(required).issubset(frame.columns):
            return frame
    raise ValueError("Required columns: " + ", ".join(required))


def parse_history(content):
    return validate_history(parse_csv(content, HISTORY_COLUMNS))


def parse_candidates(content, history):
    return validate_candidates(parse_csv(content, CANDIDATE_COLUMNS), history)


def read_public_abb(path=RAW_PATH):
    """Prefer trusted local ABB copy; otherwise fetch fixed upstream revision."""
    path = Path(path)
    if path.is_file():
        with path.open("rb") as handle:
            content = handle.read(MAX_BYTES + 1)
    else:
        with urlopen(SOURCE_URL, timeout=20) as response:
            content = response.read(MAX_BYTES + 1)
    raw = parse_history(content)
    if (len(raw) != 25594 or raw["Name"].nunique() != 89
            or sorted(raw["Cycle"].unique()) != list(range(1, 353))
            or int(raw["Verdict"].sum()) != 4956):
        raise ValueError("ABB dataset does not match expected source counts.")
    return raw


def split_replay(raw, cycle):
    """Return strictly prior history, candidate IDs and separate first-run labels."""
    raw = validate_history(raw)
    history = raw.loc[raw["Cycle"] < cycle].copy()
    observed = raw.loc[raw["Cycle"] == cycle].sort_values("Id")
    if history.empty or observed.empty:
        raise ValueError("Choose an existing cycle with completed prior history.")
    first = observed.drop_duplicates(["Name", "Cycle"], keep="first")
    candidates = first[CANDIDATE_COLUMNS].copy()
    labels = first[CANDIDATE_COLUMNS + ["Verdict"]].copy()
    return history, candidates, labels


def evaluate_replay(ranked, labels, fraction=0.20):
    """Attach outcomes only AFTER inference. No-failure recall is undefined."""
    if not 0 < fraction <= 1 or ranked.empty:
        raise ValueError("Invalid evaluation budget or ranking.")
    if ranked.duplicated(CANDIDATE_COLUMNS).any() or labels.duplicated(CANDIDATE_COLUMNS).any():
        raise ValueError("Duplicate test-cycle keys.")
    if "Verdict" in ranked or not labels["Verdict"].isin([0, 1]).all():
        raise ValueError("Invalid ranking or outcome data.")
    if len(ranked) != len(labels) or set(map(tuple, ranked[CANDIDATE_COLUMNS].to_numpy())) != set(map(tuple, labels[CANDIDATE_COLUMNS].to_numpy())):
        raise ValueError("Ranking and outcomes must cover identical candidates.")
    observed = ranked.merge(labels, on=CANDIDATE_COLUMNS, validate="one_to_one").sort_values("priority_rank")
    cutoff = math.ceil(len(observed) * fraction)
    total = int(observed["Verdict"].sum())
    detected = int(observed.head(cutoff)["Verdict"].sum())
    first = observed.loc[observed["Verdict"] == 1, "priority_rank"]
    return {"cutoff": cutoff, "failures": total, "detected": detected,
            "recall": detected / total if total else None,
            "first_failure": int(first.min()) if total else None}, observed


def build_abb_bundle(raw):
    """Train only the frozen ABB configuration, never on an uploaded CSV.

    Caller must supply the trusted ABB source. Validation reproduction gates inference.
    This returns an in-memory bundle; no untrusted model deserialization is needed.
    """
    features = build_training_features(raw.loc[raw["Cycle"] <= VALIDATION_END])
    train = features.loc[features["Cycle"] <= TRAIN_END]
    val = features.loc[features["Cycle"].between(TRAIN_END + 1, VALIDATION_END)]
    if len(train) != 12606 or len(val) != 4751:
        raise ValueError("Unexpected ABB training/validation row counts.")
    model = fit_frozen_model(train)
    scores = predict_scores(model, val)
    ap = float(average_precision_score(val["Verdict"], scores))
    recall = mean_recall_at_20(rank_tests(val, scores))
    if not np.allclose([ap, recall], [0.6483340170011392, 0.626904914616072], atol=1e-6, rtol=0):
        raise ValueError("Frozen validation metrics were not reproduced. Check source and library versions; baseline methods remain available.")
    return {"model": model, "validation_ap": ap, "validation_recall": recall}


def synthetic_history():
    """Small original example for offline CSV practice, not an ABB experiment."""
    return pd.DataFrame({"Id": list(range(1, 13)),
                         "Name": [10, 20, 30, 40] * 3,
                         "Cycle": [280]*4 + [281]*4 + [282]*4,
                         "Verdict": [1,0,0,1, 1,0,1,0, 1,0,0,0]})
