"""Train and save the project's CTGAN model.

Run from the project folder with: python -m src.ctgan_training
This step trains a model only; it does not generate synthetic rows.
"""
from pathlib import Path
import time

import pandas as pd
from ctgan import CTGAN

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_ctgan_ready.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "ctgan_model.pkl"
EXPECTED_CATEGORICAL_COLUMNS = ["gender", "plan_type", "network_quality", "churn"]
EXPECTED_COLUMN_COUNT = 12


def train_ctgan(data_path=DATA_PATH, model_path=MODEL_PATH):
    """Fit CTGAN to the prepared table, save it, and reload it for verification."""
    data_path = Path(data_path)
    model_path = Path(model_path)
    if not data_path.is_file():
        raise FileNotFoundError(
            f"CTGAN-ready dataset not found: {data_path}. Run preprocessing first."
        )

    print("=" * 41)
    print("       CTGAN MODEL TRAINING")
    print("=" * 41)
    print("\nLoading telecom dataset...\n")
    data = pd.read_csv(data_path)
    if len(data) != 5_000:
        raise ValueError(f"Expected 5,000 training rows, found {len(data)}.")
    if len(data.columns) != EXPECTED_COLUMN_COUNT:
        raise ValueError(f"Expected 12 columns, found {len(data.columns)}.")
    if "customer_id" in data.columns:
        raise ValueError("customer_id must be excluded from CTGAN training data.")
    if data.isna().any().any():
        raise ValueError("Training data contains missing values. Run preprocessing first.")

    categorical_columns = [column for column in EXPECTED_CATEGORICAL_COLUMNS if column in data.columns]
    if categorical_columns != EXPECTED_CATEGORICAL_COLUMNS:
        raise ValueError(f"Missing categorical columns: {EXPECTED_CATEGORICAL_COLUMNS}")

    print("Dataset loaded successfully!\n")
    print(f"Total Records: {len(data)}")
    print(f"Total Columns: {len(data.columns)}\n")
    print("Categorical Columns:")
    for column in categorical_columns:
        print(f"- {column}")
    print("\nInitializing CTGAN Model...\n")
    print("Epochs: 100")
    print("Batch Size: 500\n")
    print("Training CTGAN model...\n")

    model = CTGAN(epochs=100, batch_size=500, verbose=False)
    start_time = time.perf_counter()
    model.fit(data, discrete_columns=categorical_columns)
    duration_seconds = time.perf_counter() - start_time

    print("\nTraining completed successfully!")
    print(f"Training Duration: {duration_seconds / 60:.1f} minutes\n")
    print("Saving trained model...")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(model_path))
    print("\nModel saved successfully!")
    print(f"Location:\n{model_path.relative_to(PROJECT_ROOT)}\n")

    print("Verifying saved model...")
    loaded_model = CTGAN.load(str(model_path))
    if not isinstance(loaded_model, CTGAN):
        raise RuntimeError("Saved artifact did not reload as a CTGAN model.")
    if any(getattr(loaded_model, name, None) is None for name in ("_generator", "_transformer", "_data_sampler")):
        raise RuntimeError("The reloaded CTGAN model is missing fitted model components.")
    print("Model loaded successfully!")
    print("=" * 41)
    return loaded_model


if __name__ == "__main__":
    train_ctgan()


