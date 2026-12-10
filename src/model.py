"""Frozen model definition and trusted local model persistence."""
from pathlib import Path

import joblib
import numpy as np
import sklearn
import xgboost
from xgboost import XGBClassifier

from .config import ROOT, SELECTED_FEATURES, TRAIN_END

MODEL_PATH = ROOT / "models/xgb_model.joblib"
EXPERIMENT_ID = "XGB-8F-D5-W5"
MODEL_PARAMS = {
    "objective": "binary:logistic",
    "n_estimators": 100,
    "learning_rate": 0.05,
    "max_depth": 5,
    "min_child_weight": 5,
    "eval_metric": "logloss",
    "tree_method": "hist",
    "random_state": 42,
    "n_jobs": -1,
}


def create_model():
    """Create the model selected on validation, not on the test set."""
    return XGBClassifier(**MODEL_PARAMS)


def predict_scores(model, features):
    """Return class-1 risk scores in the frozen feature order."""
    X = features[SELECTED_FEATURES]
    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("Model features must be finite")
    if list(model.classes_) != [0, 1]:
        raise ValueError("Expected binary classes [0, 1]")
    scores = np.asarray(model.predict_proba(X)[:, 1], dtype=float)
    if scores.shape != (len(X),) or not np.isfinite(scores).all():
        raise ValueError("Invalid prediction scores")
    if ((scores < 0) | (scores > 1)).any():
        raise ValueError("Risk scores must be between 0 and 1")
    return scores


def save_model_bundle(model, validation_metrics, train_rows, path=MODEL_PATH):
    """Save a local model together with its input contract and provenance."""
    bundle = {
        "model": model,
        "metadata": {
            "experiment_id": EXPERIMENT_ID,
            "features": SELECTED_FEATURES.copy(),
            "train_end": TRAIN_END,
            "train_rows": int(train_rows),
            "parameters": MODEL_PARAMS.copy(),
            "validation_metrics": dict(validation_metrics),
            "versions": {"xgboost": xgboost.__version__, "sklearn": sklearn.__version__},
        },
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)
    return path


def load_model_bundle(path=MODEL_PATH):
    """Load only a model generated locally by this project. Never upload arbitrary pickle/joblib files."""
    bundle = joblib.load(Path(path))
    metadata = bundle["metadata"]
    model = bundle["model"]
    if metadata["experiment_id"] != EXPERIMENT_ID or metadata["features"] != SELECTED_FEATURES:
        raise ValueError("Model feature/configuration mismatch")
    if metadata["train_end"] != TRAIN_END or metadata["parameters"] != MODEL_PARAMS:
        raise ValueError("Model training configuration mismatch")
    if metadata["versions"] != {"xgboost": xgboost.__version__, "sklearn": sklearn.__version__}:
        raise ValueError("Model library versions differ; retrain with the current environment")
    if not isinstance(model, XGBClassifier) or list(model.classes_) != [0, 1]:
        raise ValueError("Unexpected model type or classes")
    if model.get_booster().feature_names != SELECTED_FEATURES:
        raise ValueError("Stored model input order mismatch")
    return bundle
