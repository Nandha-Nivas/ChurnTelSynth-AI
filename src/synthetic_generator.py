"""Generate new telecom records from the trained CTGAN model.

Run from the project folder, for example:
    python -m src.synthetic_generator --rows 5000
"""
import argparse
import sys
from pathlib import Path
import time

import numpy as np
import pandas as pd

from src.schema import NUMERIC_RANGES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "ctgan_model.pkl"
ORIGINAL_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_ctgan_ready.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
MIN_ROWS = 10
MAX_ROWS = 10_000
DEFAULT_ROWS = 5_000

# The already-trained model learned the original Step 2 category names. These
# explicit, documented conversions make its output match Step 5's requested
# vocabulary without retraining or silently discarding learned categories.
PLAN_CATEGORY_MAP = {"Basic": "Prepaid", "Standard": "Prepaid", "Premium": "Postpaid"}
NETWORK_CATEGORY_MAP = {"Poor": "Poor", "Fair": "Average", "Good": "Good"}
CATEGORY_MAPS = {
    "gender": {"Female": "Female", "Male": "Male", "Other": "Other"},
    "plan_type": PLAN_CATEGORY_MAP,
    "network_quality": NETWORK_CATEGORY_MAP,
    "churn": {"Yes": "Yes", "No": "No"},
}
VALID_CATEGORIES = {
    "gender": {"Male", "Female", "Other"},
    "plan_type": {"Prepaid", "Postpaid"},
    "network_quality": {"Poor", "Average", "Good", "Excellent"},
    "churn": {"Yes", "No"},
}
INTEGER_COLUMNS = [
    "age", "monthly_recharge", "call_minutes", "complaints",
    "customer_tenure", "payment_delay_days", "customer_support_calls",
]
SYNTHETIC_COLUMNS = [
    "customer_id", "age", "gender", "plan_type", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "network_quality",
    "customer_tenure", "payment_delay_days", "customer_support_calls", "churn",
]
FEATURE_COLUMNS = [column for column in SYNTHETIC_COLUMNS if column != "customer_id"]
MODEL_COLUMNS = ["age", "gender", "plan_type", "network_quality", "monthly_recharge", "internet_usage_gb", "call_minutes", "complaints", "customer_tenure", "payment_delay_days", "customer_support_calls", "churn"]


def parse_arguments(args=None):
    """Read and validate the requested number of generated records."""
    parser = argparse.ArgumentParser(description="Generate synthetic telecom customers using CTGAN.")
    parser.add_argument(
        "--rows", type=int, default=DEFAULT_ROWS,
        help=f"Number of customers to generate ({MIN_ROWS}-{MAX_ROWS}; default: {DEFAULT_ROWS}).",
    )
    options = parser.parse_args(args)
    if not MIN_ROWS <= options.rows <= MAX_ROWS:
        parser.error(f"--rows must be between {MIN_ROWS} and {MAX_ROWS}.")
    return options


def _apply_category_mappings(data):
    """Translate known trained-model labels; report and reject unknown labels."""
    for column, mapping in CATEGORY_MAPS.items():
        observed = set(data[column].dropna().astype(str).unique())
        unexpected = observed - set(mapping)
        if unexpected:
            message = f"Unexpected {column} categories produced by CTGAN: {sorted(unexpected)}"
            print(message)
            raise ValueError(message)

        changed_counts = {}
        for original, target in mapping.items():
            if original != target:
                count = int(data[column].eq(original).sum())
                if count:
                    changed_counts[f"{original} -> {target}"] = count
        if changed_counts:
            print(f"Known {column} category conversions: {changed_counts}")
        data[column] = data[column].map(mapping)

        invalid_output = set(data[column].dropna().astype(str).unique()) - VALID_CATEGORIES[column]
        if invalid_output:
            message = f"Invalid {column} categories after conversion: {sorted(invalid_output)}"
            print(message)
            raise ValueError(message)
    return data


def _correct_numeric_values(data):
    """Round integer features and clip numeric features to valid limits."""
    corrected = {}
    for column, (minimum, maximum) in NUMERIC_RANGES.items():
        original = pd.to_numeric(data[column], errors="coerce")
        if original.isna().any():
            raise ValueError(f"CTGAN generated missing or non-numeric values in '{column}'.")
        values = original.copy()
        if column in INTEGER_COLUMNS:
            values = values.round()
        values = values.clip(lower=minimum, upper=maximum)
        corrected[column] = int((~np.isclose(original.to_numpy(), values.to_numpy())).sum())
        data[column] = values.astype("int64") if column in INTEGER_COLUMNS else values.astype("float64")
    return data, corrected


def _category_distribution(data, column):
    """Return counts and percentages for an output category column."""
    counts = data[column].value_counts().sort_index()
    return {key: {"count": int(value), "percent": round(value / len(data) * 100, 1)} for key, value in counts.items()}


def dataframe_to_csv_bytes(data):
    """Serialize a generated DataFrame in the format Streamlit downloads."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("CSV download data must be a pandas DataFrame.")
    if data.empty:
        raise ValueError("Cannot prepare a CSV download from an empty dataset.")
    return data.to_csv(index=False).encode("utf-8")


def _print_comparison(original, synthetic):
    """Compare simple numeric summaries and selected category distributions."""
    original_summary = {
        "Average monthly recharge": original["monthly_recharge"].mean(),
        "Average internet usage (GB)": original["internet_usage_gb"].mean(),
        "Average call minutes": original["call_minutes"].mean(),
        "Average complaints": original["complaints"].mean(),
        "Churn percentage": original["churn"].eq("Yes").mean() * 100,
    }
    synthetic_summary = {
        "Average monthly recharge": synthetic["monthly_recharge"].mean(),
        "Average internet usage (GB)": synthetic["internet_usage_gb"].mean(),
        "Average call minutes": synthetic["call_minutes"].mean(),
        "Average complaints": synthetic["complaints"].mean(),
        "Churn percentage": synthetic["churn"].eq("Yes").mean() * 100,
    }
    comparison = pd.DataFrame({"Original": original_summary, "Synthetic": synthetic_summary})
    print("\nOriginal vs synthetic summary:")
    print(comparison.round(2).to_string())

    # Convert original category names to the same labels used in the output.
    comparable_original = original.copy()
    for column, mapping in CATEGORY_MAPS.items():
        comparable_original[column] = comparable_original[column].map(mapping)
    print("\nChurn distribution (count and percent):")
    print("Original:", _category_distribution(comparable_original, "churn"))
    print("Synthetic:", _category_distribution(synthetic, "churn"))
    print("\nNetwork quality distribution (count and percent):")
    print("Original:", _category_distribution(comparable_original, "network_quality"))
    print("Synthetic:", _category_distribution(synthetic, "network_quality"))
    print("\nAverages alone do not prove that synthetic data is realistic.")


def generate_synthetic_data(rows=DEFAULT_ROWS, save_path=OUTPUT_PATH, model=None):
    """Generate and validate data, optionally saving it to a CSV."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not MIN_ROWS <= rows <= MAX_ROWS:
        raise ValueError(f"Requested row count must be between {MIN_ROWS} and {MAX_ROWS}.")
    if model is None and not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained CTGAN model is missing: {MODEL_PATH}. Train it in Step 4 first; "
            "this command will not retrain it."
        )
    if not ORIGINAL_DATA_PATH.is_file():
        raise FileNotFoundError(f"Original CTGAN training data is missing: {ORIGINAL_DATA_PATH}")

    if model is None:
        # Import only when generation is requested. This keeps the data
        # validation helpers importable in environments where CTGAN's native
        # PyTorch dependencies are unavailable.
        try:
            from ctgan import CTGAN
        except ImportError as error:
            raise RuntimeError(
                "CTGAN could not be loaded. Install the project requirements "
                "in an approved Python environment."
            ) from error
        print("Loading trained CTGAN model...")
        model = CTGAN.load(str(MODEL_PATH))
    else:
        print("Using cached trained CTGAN model...")
        try:
            from ctgan import CTGAN
        except ImportError as error:
            raise RuntimeError(
                "CTGAN could not be imported, so the supplied model cannot be verified "
                "or sampled in this Python environment."
            ) from error
    if not isinstance(model, CTGAN):
        raise RuntimeError("The saved file did not load as a CTGAN model.")
    if any(getattr(model, name, None) is None for name in ("_generator", "_transformer", "_data_sampler")):
        raise RuntimeError("The loaded CTGAN model is missing trained components.")
    print("CTGAN model loaded successfully!\n")

    original = pd.read_csv(ORIGINAL_DATA_PATH)
    if list(original.columns) != MODEL_COLUMNS:
        raise ValueError("Original CTGAN training data columns do not match the expected feature schema.")

    print(f"Generating {rows:,} synthetic customer records...")
    start_time = time.perf_counter()
    synthetic_features = model.sample(rows)
    generation_seconds = time.perf_counter() - start_time

    if len(synthetic_features) != rows:
        raise RuntimeError(f"CTGAN returned {len(synthetic_features)} rows; expected {rows}.")
    missing_features = set(FEATURE_COLUMNS) - set(synthetic_features.columns)
    extra_features = set(synthetic_features.columns) - set(FEATURE_COLUMNS)
    if missing_features or extra_features:
        raise ValueError(f"Generated schema mismatch. Missing: {sorted(missing_features)}; unexpected: {sorted(extra_features)}")

    synthetic_features = synthetic_features[FEATURE_COLUMNS].copy()
    synthetic_features = _apply_category_mappings(synthetic_features)
    synthetic_features, corrected_counts = _correct_numeric_values(synthetic_features)
    synthetic_features["customer_id"] = [f"S{index:05d}" for index in range(1, rows + 1)]
    synthetic = synthetic_features[SYNTHETIC_COLUMNS].copy()
    synthetic["customer_id"] = synthetic["customer_id"].astype(str)

    missing_count = int(synthetic.isna().sum().sum())
    if missing_count:
        raise ValueError(f"Generated dataset contains {missing_count} missing values.")
    if len(synthetic) != rows:
        raise RuntimeError(f"Final dataset has {len(synthetic)} rows; expected {rows}.")
    if len(synthetic.columns) != 13 or list(synthetic.columns) != SYNTHETIC_COLUMNS:
        raise ValueError("Generated dataset does not have the expected 13-column schema.")
    if not synthetic["customer_id"].is_unique:
        raise ValueError("Generated customer IDs are not unique.")
    if not all(synthetic[column].between(*bounds).all() for column, bounds in NUMERIC_RANGES.items()):
        raise ValueError("One or more generated numerical columns are outside their valid range.")
    for column, valid_values in VALID_CATEGORIES.items():
        unexpected = set(synthetic[column].unique()) - valid_values
        if unexpected:
            raise ValueError(f"Invalid {column} categories in final data: {sorted(unexpected)}")
    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        synthetic.to_csv(save_path, index=False)
        if not save_path.is_file():
            raise OSError(f"Synthetic CSV was not saved: {save_path}")
        saved = pd.read_csv(save_path)
    else:
        saved = synthetic.copy()
    if saved.shape != (rows, 13) or int(saved.isna().sum().sum()) != 0 or not saved.customer_id.is_unique:
        raise RuntimeError("Synthetic dataset failed its final validation.")

    churn_counts = saved["churn"].value_counts()
    print("\nSynthetic dataset generated successfully!")
    print(f"Generation completed in {generation_seconds:.2f} seconds.")
    print(f"Total synthetic customers: {len(saved)}")
    print(f"Total columns: {len(saved.columns)}")
    print(f"Churn = Yes: {int(churn_counts.get('Yes', 0))}")
    print(f"Churn = No: {int(churn_counts.get('No', 0))}")
    print(f"Churn percentage: {saved['churn'].eq('Yes').mean() * 100:.1f}%")
    print(f"Average monthly recharge: ₹{saved['monthly_recharge'].mean():.2f}")
    print(f"Average internet usage: {saved['internet_usage_gb'].mean():.2f} GB")
    print(f"Average complaints: {saved['complaints'].mean():.2f}")
    print(f"Missing values: {int(saved.isna().sum().sum())}")
    print("Corrected numeric values by column:")
    for column, count in corrected_counts.items():
        print(f"- {column}: {count}")
    print("\nFirst 10 synthetic records:")
    print(saved.head(10).to_string(index=False))

    _print_comparison(original, saved)

    # Final quality checks are repeated against the reloaded artifact.
    assert len(saved) == rows
    assert list(saved.columns) == SYNTHETIC_COLUMNS
    assert saved["customer_id"].is_unique
    assert int(saved.isna().sum().sum()) == 0
    assert all(saved[column].between(*bounds).all() for column, bounds in NUMERIC_RANGES.items())
    assert all(saved[column].isin(values).all() for column, values in VALID_CATEGORIES.items())
    print("\nAll synthetic dataset quality checks passed.")
    if save_path is not None:
        print(f"Saved dataset: {save_path}")
    else:
        print("Dataset kept in memory; the existing CSV was not changed.")
    return saved, generation_seconds


def main(args=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    """Command-line entry point."""
    options = parse_arguments(args)
    generate_synthetic_data(options.rows)


if __name__ == "__main__":
    main()








