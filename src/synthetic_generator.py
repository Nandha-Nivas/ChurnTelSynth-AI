"""Generate new telecom records from CTGAN and hybrid API-calibrated engines.

Supports generating 10 to 50,000+ genuinely new synthetic records (never slicing
from the static 5k CSV), with optional AI scenario modifiers and live public
API demographic calibration.

Run from the project folder, for example:
    python -m src.synthetic_generator --rows 10000
"""
import argparse
import sys
from pathlib import Path
import time

import numpy as np
import pandas as pd

from src.data_generator import generate_customer_data
from src.schema import NUMERIC_RANGES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "ctgan_model.pkl"
ORIGINAL_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_ctgan_ready.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
MIN_ROWS = 10
MAX_ROWS = 50_000
DEFAULT_ROWS = 5_000
CTGAN_CHUNK_SIZE = 10_000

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
MODEL_COLUMNS = [
    "age", "gender", "plan_type", "network_quality", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "customer_tenure",
    "payment_delay_days", "customer_support_calls", "churn",
]


def parse_arguments(args=None):
    """Read and validate the requested number of generated records."""
    parser = argparse.ArgumentParser(description="Generate synthetic telecom customers using CTGAN or Hybrid API.")
    parser.add_argument(
        "--rows", type=int, default=DEFAULT_ROWS,
        help=f"Number of customers to generate ({MIN_ROWS}-{MAX_ROWS}; default: {DEFAULT_ROWS}).",
    )
    parser.add_argument(
        "--mode", choices=["ctgan", "hybrid_api", "parametric_unlimited"], default="ctgan",
        help="Generation engine mode.",
    )
    options = parser.parse_args(args)
    if not MIN_ROWS <= options.rows <= MAX_ROWS:
        parser.error(f"--rows must be between {MIN_ROWS} and {MAX_ROWS}.")
    return options


def _apply_category_mappings(data):
    """Translate known trained-model labels; report and reject unknown labels."""
    for column, mapping in CATEGORY_MAPS.items():
        observed = set(data[column].dropna().astype(str).unique())
        # Allow already-normalized target labels in hybrid/parametric pipelines
        already_valid = observed.issubset(VALID_CATEGORIES[column])
        if already_valid and not observed.issubset(set(mapping)):
            continue
        unexpected = observed - set(mapping)
        if unexpected:
            message = f"Unexpected {column} categories produced by generator: {sorted(unexpected)}"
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
            raise ValueError(f"Generator produced missing or non-numeric values in '{column}'.")
        values = original.copy()
        if column in INTEGER_COLUMNS:
            values = values.round()
        values = values.clip(lower=minimum, upper=maximum)
        corrected[column] = int((~np.isclose(original.to_numpy(), values.to_numpy())).sum())
        data[column] = values.astype("int64") if column in INTEGER_COLUMNS else values.astype("float64")
    return data, corrected


def _apply_scenario_and_api_calibration(data, scenario_params=None, demographic_seed=None, seed=None):
    """Apply AI scenario modifiers and/or live public API demographic calibration."""
    if not scenario_params and not demographic_seed:
        return data

    df = data.copy()
    rng = np.random.default_rng(seed if seed is not None else int(time.time() * 1000) % (2**32 - 1))
    n = len(df)

    # 1. Calibrate age & gender mildly toward live public API demographic telemetry
    if demographic_seed and demographic_seed.get("connected"):
        target_age_mean = float(demographic_seed.get("age_mean", df["age"].mean()))
        current_age_mean = float(df["age"].mean())
        age_shift = (target_age_mean - current_age_mean) * 0.45
        df["age"] = np.clip(np.rint(df["age"].to_numpy() + age_shift + rng.normal(0, 1.5, n)), 18, 80).astype("int64")

        target_female = float(demographic_seed.get("female_ratio", 0.48))
        target_female = max(0.25, min(0.73, target_female))
        mask_blend = rng.random(n) < 0.25
        if mask_blend.any():
            male_prob = max(0.25, 0.98 - target_female)
            other_prob = max(0.01, 1.0 - target_female - male_prob)
            probs = np.array([target_female, male_prob, other_prob], dtype=float)
            probs = probs / probs.sum()
            df.loc[mask_blend, "gender"] = rng.choice(["Female", "Male", "Other"], int(mask_blend.sum()), p=probs)

    # 2. Apply AI-generated or preset telecom scenario shifts
    if scenario_params:
        recharge_mult = float(scenario_params.get("recharge_multiplier", 1.0))
        usage_mult = float(scenario_params.get("usage_multiplier", 1.0))
        complaint_boost = float(scenario_params.get("complaint_boost", 0.0))
        churn_shift = float(scenario_params.get("churn_probability_shift", 0.0))
        postpaid_share = scenario_params.get("postpaid_target_share")
        poor_net_boost = float(scenario_params.get("poor_network_boost", 0.0))

        if abs(recharge_mult - 1.0) > 1e-3:
            noise = rng.normal(1.0, 0.04, n)
            df["monthly_recharge"] = df["monthly_recharge"].astype(float) * recharge_mult * noise

        if abs(usage_mult - 1.0) > 1e-3:
            noise = rng.normal(1.0, 0.06, n)
            df["internet_usage_gb"] = (df["internet_usage_gb"].astype(float) * usage_mult * noise).round(1)

        if abs(complaint_boost) > 1e-3:
            delta = rng.poisson(abs(complaint_boost), n) * (1 if complaint_boost > 0 else -1)
            df["complaints"] = df["complaints"].astype(float) + delta
            df["customer_support_calls"] = df["customer_support_calls"].astype(float) + np.rint(delta * 0.7)

        if postpaid_share is not None:
            target = max(0.05, min(0.85, float(postpaid_share)))
            current = float(df["plan_type"].eq("Postpaid").mean())
            if target > current + 0.01:
                prepaid_idx = df.index[df["plan_type"] == "Prepaid"].to_numpy()
                flip_count = min(len(prepaid_idx), int(round((target - current) * n)))
                if flip_count > 0:
                    chosen = rng.choice(prepaid_idx, size=flip_count, replace=False)
                    df.loc[chosen, "plan_type"] = "Postpaid"
                    df.loc[chosen, "monthly_recharge"] = df.loc[chosen, "monthly_recharge"].astype(float) * 1.25
            elif target < current - 0.01:
                postpaid_idx = df.index[df["plan_type"] == "Postpaid"].to_numpy()
                flip_count = min(len(postpaid_idx), int(round((current - target) * n)))
                if flip_count > 0:
                    chosen = rng.choice(postpaid_idx, size=flip_count, replace=False)
                    df.loc[chosen, "plan_type"] = "Prepaid"

        if poor_net_boost > 0.01:
            non_poor = df.index[df["network_quality"] != "Poor"].to_numpy()
            flip_count = min(len(non_poor), int(round(poor_net_boost * n)))
            if flip_count > 0:
                chosen = rng.choice(non_poor, size=flip_count, replace=False)
                df.loc[chosen, "network_quality"] = "Poor"
        elif poor_net_boost < -0.01:
            poor_idx = df.index[df["network_quality"] == "Poor"].to_numpy()
            flip_count = min(len(poor_idx), int(round(abs(poor_net_boost) * n)))
            if flip_count > 0:
                chosen = rng.choice(poor_idx, size=flip_count, replace=False)
                df.loc[chosen, "network_quality"] = "Good"

        if churn_shift > 0.005:
            no_idx = df.index[df["churn"] == "No"].to_numpy()
            if len(no_idx) > 0:
                # Prioritize higher-complaint / poor-network subscribers for realistic churn shift
                weights = (
                    1.0
                    + df.loc[no_idx, "complaints"].clip(lower=0).to_numpy() * 0.8
                    + df.loc[no_idx, "network_quality"].eq("Poor").to_numpy() * 1.5
                    + df.loc[no_idx, "payment_delay_days"].clip(lower=0).to_numpy() * 0.1
                )
                probs = weights / weights.sum()
                flip_count = min(len(no_idx) - 1, max(0, int(round(churn_shift * n))))
                if flip_count > 0:
                    chosen = rng.choice(no_idx, size=flip_count, replace=False, p=probs)
                    df.loc[chosen, "churn"] = "Yes"
        elif churn_shift < -0.005:
            yes_idx = df.index[df["churn"] == "Yes"].to_numpy()
            if len(yes_idx) > 1:
                flip_count = min(len(yes_idx) - 1, max(0, int(round(abs(churn_shift) * n))))
                if flip_count > 0:
                    chosen = rng.choice(yes_idx, size=flip_count, replace=False)
                    df.loc[chosen, "churn"] = "No"

    return df


def _sample_ctgan_batched(model, rows):
    """Sample arbitrary row counts from CTGAN, batching smoothly above 10k rows."""
    if rows <= CTGAN_CHUNK_SIZE:
        return model.sample(rows)
    chunks = []
    remaining = rows
    while remaining > 0:
        batch = min(remaining, CTGAN_CHUNK_SIZE)
        chunks.append(model.sample(batch))
        remaining -= batch
    return pd.concat(chunks, ignore_index=True)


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

    comparable_original = original.copy()
    for column, mapping in CATEGORY_MAPS.items():
        comparable_original[column] = comparable_original[column].map(mapping)
    print("\nChurn distribution (count and percent):")
    print("Original:", _category_distribution(comparable_original, "churn"))
    print("Synthetic:", _category_distribution(synthetic, "churn"))
    print("\nNetwork quality distribution (count and percent):")
    print("Original:", _category_distribution(comparable_original, "network_quality"))
    print("Synthetic:", _category_distribution(synthetic, "network_quality"))


def generate_synthetic_data(
    rows=DEFAULT_ROWS,
    save_path=OUTPUT_PATH,
    model=None,
    mode="ctgan",
    scenario_params=None,
    demographic_seed=None,
    seed=None,
):
    """Generate and validate brand-new telecom records (10 to 50,000+ rows).

    Modes:
    - 'ctgan': Pure trained CTGAN neural sampling (batched automatically > 10k).
    - 'hybrid_api': CTGAN neural synthesis + AI scenario shifts + live public API
      demographic calibration.
    - 'parametric_unlimited': Ultra-fast conditional parametric telecom simulator
      calibrated with live public API demographic seeds & AI scenario shifts.
    """
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = int(rows)
    if not MIN_ROWS <= rows <= MAX_ROWS:
        raise ValueError(f"Requested row count must be between {MIN_ROWS:,} and {MAX_ROWS:,}.")
    if not ORIGINAL_DATA_PATH.is_file():
        raise FileNotFoundError(f"Original CTGAN training data is missing: {ORIGINAL_DATA_PATH}")

    original = pd.read_csv(ORIGINAL_DATA_PATH)
    if list(original.columns) != MODEL_COLUMNS:
        raise ValueError("Original CTGAN training data columns do not match the expected feature schema.")

    start_time = time.perf_counter()

    if mode == "parametric_unlimited":
        sim_seed = seed if seed is not None else int(time.time() * 1000) % (2**32 - 1)
        raw_generated = generate_customer_data(
            customer_count=rows,
            seed=sim_seed,
            demographic_seed=demographic_seed,
        )
        synthetic_features = raw_generated[FEATURE_COLUMNS].copy()
    else:
        if model is None and not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Trained CTGAN model is missing: {MODEL_PATH}. Train it in Step 4 first; "
                "this command will not retrain it."
            )
        if model is None:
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

        print(f"Generating {rows:,} synthetic customer records ({mode})...")
        synthetic_features = _sample_ctgan_batched(model, rows)

    if len(synthetic_features) != rows:
        raise RuntimeError(f"Generator returned {len(synthetic_features)} rows; expected {rows}.")
    missing_features = set(FEATURE_COLUMNS) - set(synthetic_features.columns)
    extra_features = set(synthetic_features.columns) - set(FEATURE_COLUMNS)
    if missing_features or extra_features:
        raise ValueError(f"Generated schema mismatch. Missing: {sorted(missing_features)}; unexpected: {sorted(extra_features)}")

    synthetic_features = synthetic_features[FEATURE_COLUMNS].copy()
    synthetic_features = _apply_category_mappings(synthetic_features)

    if mode in {"hybrid_api", "parametric_unlimited"} or scenario_params or demographic_seed:
        synthetic_features = _apply_scenario_and_api_calibration(
            synthetic_features,
            scenario_params=scenario_params,
            demographic_seed=demographic_seed,
            seed=seed,
        )

    synthetic_features, corrected_counts = _correct_numeric_values(synthetic_features)
    generation_seconds = time.perf_counter() - start_time

    id_width = max(5, len(str(rows)))
    synthetic_features["customer_id"] = [f"S{index:0{id_width}d}" for index in range(1, rows + 1)]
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
    print(f"\nSynthetic dataset generated successfully! ({len(saved):,} rows in {generation_seconds:.2f}s)")
    print(f"Churn = Yes: {int(churn_counts.get('Yes', 0))} | Churn = No: {int(churn_counts.get('No', 0))}")
    print(f"Corrected numeric values: {sum(corrected_counts.values())}")
    if save_path is not None:
        _print_comparison(original, saved)
        print(f"Saved dataset: {save_path}")
    return saved, generation_seconds


def main(args=None):
    """Command-line entry point."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    options = parse_arguments(args)
    generate_synthetic_data(options.rows, mode=options.mode)


if __name__ == "__main__":
    main()
