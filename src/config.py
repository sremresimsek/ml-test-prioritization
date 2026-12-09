from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data/raw/paintcontrol.csv"
REFERENCE_PATH = ROOT / "data/processed/features.csv"
MODULAR_PATH = ROOT / "data/processed/features_modular.csv"

FEATURE_COLUMNS = [
    "history_count", "failure_count", "failure_rate", "has_history",
    "last_verdict_result", "failure_rate_last_5", "failure_rate_last_10",
    "failure_streak", "cycles_since_last_run",
]
SELECTED_FEATURES = [f for f in FEATURE_COLUMNS if f != "last_verdict_result"]
TARGET = "Verdict"
TRAIN_END = 211
VALIDATION_END = 281
TEST_END = 352
