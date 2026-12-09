import pandas as pd
from pandas.testing import assert_frame_equal

from .config import RAW_PATH, REFERENCE_PATH, MODULAR_PATH, FEATURE_COLUMNS
from .data import load_history
from .features import build_training_features, build_next_cycle_features


def main():
    raw = load_history(RAW_PATH)
    result = build_training_features(raw)
    reference = pd.read_csv(REFERENCE_PATH)
    columns = ["Id", "Name", "Cycle", "Verdict"] + FEATURE_COLUMNS

    # Compare all prediction rows and feature values, not display metadata.
    assert_frame_equal(
        result[columns].reset_index(drop=True),
        reference[columns].sort_values(["Cycle", "Id"]).reset_index(drop=True),
        check_dtype=False, rtol=1e-10, atol=1e-12,
    )
    print("Notebook parity passed:", result.shape)

    # Rebuild one historical cycle as if its outcomes were not yet available.
    cycle = 282
    past = raw.loc[raw["Cycle"] < cycle]
    expected = result.loc[result["Cycle"] == cycle]
    candidates = expected[["Name", "Cycle"]]
    actual = build_next_cycle_features(past, candidates)
    cols = ["Name", "Cycle"] + FEATURE_COLUMNS
    assert_frame_equal(
        actual[cols].sort_values("Name").reset_index(drop=True),
        expected[cols].sort_values("Name").reset_index(drop=True),
        check_dtype=False, rtol=1e-10, atol=1e-12,
    )
    print("Offline/online parity passed for cycle 282.")

    MODULAR_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(MODULAR_PATH, index=False)
    print("Saved:", MODULAR_PATH)


if __name__ == "__main__":
    main()
