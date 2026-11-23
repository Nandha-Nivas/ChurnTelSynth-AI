"""Clean telecom customer records and prepare a CTGAN-ready CSV.

Run from the project folder with: python -m src.data_preprocessing
"""
from pathlib import Path

import pandas as pd

from src.schema import NUMERIC_RANGES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = PROJECT_ROOT / "data" / "raw" / "telecom_customers.csv"
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "processed"
CLEANED_PATH = OUTPUT_DIRECTORY / "telecom_cleaned.csv"
CTGAN_PATH = OUTPUT_DIRECTORY / "telecom_ctgan_ready.csv"

CATEGORICAL_COLUMNS = ["gender", "plan_type", "network_quality", "churn"]
NUMERICAL_RANGES = NUMERIC_RANGES
NUMERICAL_COLUMNS = list(NUMERICAL_RANGES)
EXPECTED_COLUMNS = [
    "customer_id", "age", "gender", "plan_type", "network_quality",
    "monthly_recharge", "internet_usage_gb", "call_minutes", "complaints",
    "customer_tenure", "payment_delay_days", "customer_support_calls", "churn",
]
VALID_CATEGORIES = {
    "gender": ["Female", "Male", "Other"],
    "plan_type": ["Basic", "Standard", "Premium"],
    "network_quality": ["Good", "Fair", "Poor"],
    "churn": ["Yes", "No"],
}


def _print_missing_values(title, data):
    """Print a missing-cell count for every column."""
    print(title)
    counts = data.isna().sum()
    print(counts.to_string())
    print(f"Total missing cells: {int(counts.sum())}\n")


def preprocess_data(input_path=INPUT_PATH):
    """Load, clean, validate, save, and return the two prepared datasets."""
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    source = pd.read_csv(input_path)
    original_shape = source.shape
    print("=" * 68)
    print("       TELECOM DATA CLEANING AND PREPROCESSING")
    print("=" * 68)
    print(f"Original total rows: {len(source)}")
    print(f"Original total columns: {len(source.columns)}")
    print("\nFirst 10 source records:")
    print(source.head(10).to_string(index=False))
    print("\nSource column names:")
    print(", ".join(source.columns))
    print("\nSource column data types:")
    print(source.dtypes.to_string())
    _print_missing_values("\nMissing values before cleaning:", source)

    missing_columns = set(EXPECTED_COLUMNS) - set(source.columns)
    extra_columns = set(source.columns) - set(EXPECTED_COLUMNS)
    if missing_columns or extra_columns:
        raise ValueError(
            f"Raw dataset schema mismatch. Missing: {sorted(missing_columns)}; "
            f"unexpected: {sorted(extra_columns)}"
        )
    data = source[EXPECTED_COLUMNS].copy()

    # Fill missing numeric values with medians and categories with their modes.
    for column in NUMERICAL_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any():
            median = data[column].median()
            data[column] = data[column].fillna(0 if pd.isna(median) else median)
    for column in CATEGORICAL_COLUMNS:
        data[column] = data[column].astype("string").str.strip()
        if data[column].isna().any():
            mode = data[column].mode(dropna=True)
            fallback = VALID_CATEGORIES[column][0]
            data[column] = data[column].fillna(mode.iloc[0] if not mode.empty else fallback)
    data["customer_id"] = data["customer_id"].astype("string").str.strip()

    # Remove duplicate customer records by ID, keeping the first occurrence.
    duplicate_ids_found = int(data["customer_id"].duplicated(keep="first").sum())
    data = data.drop_duplicates(subset="customer_id", keep="first").copy()
    duplicate_records_removed = original_shape[0] - len(data)
    print(f"Duplicate customer IDs found: {duplicate_ids_found}")
    print(f"Duplicate records removed: {duplicate_records_removed}")
    print(f"Records after duplicate removal: {len(data)}\n")

    # Count out-of-range values, then clip them to valid limits.
    invalid_numeric_count = 0
    for column, (minimum, maximum) in NUMERICAL_RANGES.items():
        invalid_numeric_count += int((~data[column].between(minimum, maximum)).sum())
        data[column] = data[column].clip(lower=minimum, upper=maximum)

    # Replace unsupported categories with the most common valid value.
    invalid_category_count = 0
    for column, valid_values in VALID_CATEGORIES.items():
        values = data[column].astype("string")
        invalid_mask = ~values.isin(valid_values)
        invalid_category_count += int(invalid_mask.sum())
        valid_mode = values[values.isin(valid_values)].mode()
        replacement = valid_mode.iloc[0] if not valid_mode.empty else valid_values[0]
        data[column] = values.mask(invalid_mask, replacement).astype(str)

    # Preserve whole-number features as integers. Keep internet use numeric.
    integer_columns = [
        "age", "monthly_recharge", "call_minutes", "complaints",
        "customer_tenure", "payment_delay_days", "customer_support_calls",
    ]
    for column in integer_columns:
        data[column] = data[column].round().astype("int64")
    data["internet_usage_gb"] = pd.to_numeric(data["internet_usage_gb"]).astype("float64")

    print(f"Invalid numerical values corrected by clipping: {invalid_numeric_count}")
    print(f"Invalid categorical values corrected: {invalid_category_count}\n")
    _print_missing_values("Missing values after cleaning:", data)

    # IDs are unique identifiers, so they are excluded from CTGAN features.
    ctgan_ready = data.drop(columns=["customer_id"]).copy()
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    data.to_csv(CLEANED_PATH, index=False)
    ctgan_ready.to_csv(CTGAN_PATH, index=False)

    # Reload the saved CSVs and validate the exact artifacts on disk.
    saved_cleaned = pd.read_csv(CLEANED_PATH)
    saved_ctgan = pd.read_csv(CTGAN_PATH)
    assert len(saved_cleaned) == 5_000, f"Expected 5,000 records, found {len(saved_cleaned)}."
    assert saved_cleaned.shape[1] == 13
    assert saved_ctgan.shape == (5_000, 12)
    assert "customer_id" not in saved_ctgan.columns
    assert int(saved_cleaned.isna().sum().sum()) == 0
    assert saved_cleaned["customer_id"].is_unique
    assert all(saved_cleaned[column].between(*bounds).all() for column, bounds in NUMERICAL_RANGES.items())
    assert all(saved_cleaned[column].isin(valid).all() for column, valid in VALID_CATEGORIES.items())
    assert set(saved_cleaned["churn"].unique()) == {"Yes", "No"}
    assert CLEANED_PATH.is_file() and CTGAN_PATH.is_file()

    print("SUMMARY")
    print(f"1. Original dataset shape: {original_shape}")
    print(f"2. Cleaned dataset shape: {saved_cleaned.shape}")
    print(f"3. CTGAN-ready dataset shape: {saved_ctgan.shape}")
    print(f"4. Missing values before cleaning: {int(source.isna().sum().sum())}")
    print(f"5. Missing values after cleaning: {int(saved_cleaned.isna().sum().sum())}")
    print(f"6. Duplicate records removed: {duplicate_records_removed}")
    print(f"7. Categorical columns: {CATEGORICAL_COLUMNS}")
    print(f"8. Numerical columns: {NUMERICAL_COLUMNS}")
    print(f"9. Churn distribution: {saved_cleaned['churn'].value_counts().to_dict()}")
    print(f"10. First 10 cleaned records:\n{saved_cleaned.head(10).to_string(index=False)}")
    print(f"\nInvalid numerical values corrected: {invalid_numeric_count}")
    print(f"Invalid categorical values corrected: {invalid_category_count}")
    print("Validation checks: PASSED")
    print(f"Cleaned dataset saved to: {CLEANED_PATH.relative_to(PROJECT_ROOT)}")
    print(f"CTGAN-ready dataset saved to: {CTGAN_PATH.relative_to(PROJECT_ROOT)}")
    print("=" * 68)
    return saved_cleaned, saved_ctgan


if __name__ == "__main__":
    preprocess_data()
