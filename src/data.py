import numpy as np
import pandas as pd


def _integer_columns(data, columns):
    """Check required integer columns and return a normalized copy."""
    missing = set(columns) - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    result = data.copy()
    for column in columns:
        values = pd.to_numeric(result[column], errors="coerce")
        if not np.isfinite(values.to_numpy(dtype=float)).all():
            raise ValueError(f"Invalid or missing values in {column}")
        if not (values % 1 == 0).all():
            raise ValueError(f"{column} must contain integers")
        result[column] = values.astype("int64")
    return result


def validate_history(data):
    """Validate completed execution records; keep repeat executions."""
    result = _integer_columns(data, ["Id", "Name", "Cycle", "Verdict"])
    if (result[["Id", "Name", "Cycle"]] <= 0).any().any():
        raise ValueError("Id, Name and Cycle must be positive integers")
    if not result["Verdict"].isin([0, 1]).all():
        raise ValueError("Verdict must be 0 or 1")
    if not result["Id"].is_unique:
        raise ValueError("Execution Id must be unique")
    return result.sort_values(["Name", "Cycle", "Id"]).reset_index(drop=True)


def load_history(path):
    """Read the original semicolon-separated ABB execution log."""
    return validate_history(pd.read_csv(path, sep=";"))


def validate_candidates(data, history):
    """Validate a single upcoming cycle; its results must not be supplied."""
    if "Verdict" in data.columns:
        raise ValueError("Upcoming tests must not contain Verdict")
    result = _integer_columns(data, ["Name", "Cycle"])[["Name", "Cycle"]]
    if result.empty or result["Cycle"].nunique() != 1:
        raise ValueError("Provide tests for exactly one upcoming cycle")
    if (result <= 0).any().any():
        raise ValueError("Name and Cycle must be positive integers")
    if result.duplicated(["Name", "Cycle"]).any():
        raise ValueError("Duplicate tests in the upcoming cycle")
    if not history.empty and result["Cycle"].iloc[0] <= history["Cycle"].max():
        raise ValueError("Upcoming cycle must be after all completed cycles")
    return result.sort_values("Name").reset_index(drop=True)
