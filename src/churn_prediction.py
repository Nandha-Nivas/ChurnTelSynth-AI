"""Train and evaluate a Random Forest churn prediction pipeline.

Run from the project folder with: python -m src.churn_prediction
"""
from pathlib import Path
import json
import sys

import joblib
from PIL import Image, ImageDraw, ImageFont

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

try:
    import plotly.graph_objects as go
except ImportError:
    go = None
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.schema import NUMERIC_RANGES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_cleaned.csv"
SYNTHETIC_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"
METRICS_PATH = PROJECT_ROOT / "models" / "churn_metrics.json"
IMPORTANCE_CHART_PATH = PROJECT_ROOT / "models" / "feature_importance.png"

CATEGORICAL_FEATURES = ["gender", "plan_type", "network_quality"]
NUMERICAL_FEATURES = [
    "age", "monthly_recharge", "internet_usage_gb", "call_minutes",
    "complaints", "customer_tenure", "payment_delay_days", "customer_support_calls",
]
FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES
TARGET = "churn"
TARGET_MAP = {"No": 0, "Yes": 1}

# Step 5 collapsed the original plan/network labels for its output. These
# explicit reverse mappings are used only to give the trained model known
# categories during exploratory evaluation; Prepaid cannot distinguish Basic
# from Standard, so it maps to Standard as a documented approximation.
SYNTHETIC_CATEGORY_MAPS = {
    "plan_type": {"Prepaid": "Standard", "Postpaid": "Premium"},
    "network_quality": {"Average": "Fair"},
}


def _validate_dataset(data, name):
    """Check that a dataset includes the required feature and target columns."""
    required = set(FEATURES + [TARGET])
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"{name} dataset is missing required columns: {sorted(missing)}")
    labels = set(data[TARGET].dropna().astype(str).unique())
    invalid_labels = labels - set(TARGET_MAP)
    if invalid_labels:
        raise ValueError(f"{name} dataset has invalid churn labels: {sorted(invalid_labels)}")
    if data[TARGET].isna().any():
        raise ValueError(f"{name} dataset contains missing churn labels.")
    if data[FEATURES].isna().any().any():
        raise ValueError(f"{name} dataset contains missing feature values.")


def _make_pipeline():
    """Create one-hot preprocessing and the Random Forest classifier."""
    preprocessing = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
            ("numerical", "passthrough", NUMERICAL_FEATURES),
        ]
    )
    classifier = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced",
    )
    return Pipeline([
        ("preprocessor", preprocessing),
        ("classifier", classifier),
    ])


def _calculate_metrics(model, features, true_labels, include_roc_auc=False):
    """Return common classification metrics as plain Python values."""
    predictions = model.predict(features)
    positive_class_index = list(model.named_steps["classifier"].classes_).index(1)
    probabilities = model.predict_proba(features)[:, positive_class_index]
    results = {
        "accuracy": float(accuracy_score(true_labels, predictions)),
        "precision": float(precision_score(true_labels, predictions, zero_division=0)),
        "recall": float(recall_score(true_labels, predictions, zero_division=0)),
        "f1_score": float(f1_score(true_labels, predictions, zero_division=0)),
        "confusion_matrix": confusion_matrix(true_labels, predictions, labels=[0, 1]).tolist(),
    }
    if include_roc_auc:
        results["roc_auc"] = float(roc_auc_score(true_labels, probabilities))
    return results


def _align_synthetic_categories(data):
    """Translate Step 5 labels back to known training labels for evaluation."""
    aligned = data.copy()
    for column, mapping in SYNTHETIC_CATEGORY_MAPS.items():
        aligned[column] = aligned[column].replace(mapping)
    return aligned


def _save_feature_importance(model):
    """Create an interactive Plotly chart and save a PNG preview."""
    preprocessing = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]
    feature_names = preprocessing.get_feature_names_out()
    importance = pd.Series(classifier.feature_importances_, index=feature_names)
    top_features = importance.sort_values(ascending=False).head(10).sort_values()

    IMPORTANCE_CHART_PATH.parent.mkdir(parents=True, exist_ok=True)
    if plt is not None:
        # Matplotlib creates the requested static chart when it is available.
        figure, axis = plt.subplots(figsize=(10, 6))
        axis.barh(top_features.index, top_features.values, color="#2474B5")
        axis.set_title("Top 10 Random Forest Feature Importances")
        axis.set_xlabel("Feature importance")
        axis.set_ylabel("Encoded feature")
        figure.tight_layout()
        figure.savefig(IMPORTANCE_CHART_PATH, dpi=150)
        plt.close(figure)
    elif go is not None:
        # The project's venv already includes Plotly; save its interactive chart
        # and rasterize a portable PNG preview with Pillow.
        chart = go.Figure(go.Bar(x=top_features.values, y=top_features.index, orientation="h", marker_color="#2474B5"))
        chart.update_layout(title="Top 10 Random Forest Feature Importances", xaxis_title="Feature importance", yaxis_title="Encoded feature", height=600)
        chart.write_html(str(IMPORTANCE_CHART_PATH.with_suffix(".html")), include_plotlyjs="cdn")
        image = Image.new("RGB", (1500, 800), "white")
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=18)
        title_font = ImageFont.load_default(size=28)
        draw.text((50, 25), "Top 10 Random Forest Feature Importances", fill="#222222", font=title_font)
        label_left, chart_left, chart_width = 50, 620, 790
        row_top, row_height = 110, 60
        maximum = max(float(top_features.max()), 1e-12)
        for row, (feature, value) in enumerate(top_features.sort_values(ascending=False).items()):
            y = row_top + row * row_height
            draw.text((label_left, y + 7), str(feature)[:78], fill="#222222", font=font)
            width = int(chart_width * float(value) / maximum)
            draw.rectangle((chart_left, y, chart_left + width, y + 32), fill="#2474B5")
            draw.text((chart_left + width + 10, y + 7), f"{value:.4f}", fill="#222222", font=font)
        image.save(IMPORTANCE_CHART_PATH)
    else:
        raise RuntimeError("Install matplotlib or plotly to create the feature importance chart.")

    print("\nTop 10 feature importances:")
    for feature, value in importance.sort_values(ascending=False).head(10).items():
        print(f"- {feature}: {value:.4f}")

def predict_customer_churn(customer_data, model=None):
    """Predict churn for a dict or DataFrame and return label and Yes probability.

    Example return value: {"prediction": "Yes", "probability": 0.73}
    The probability is the model's estimated probability for churn = Yes.
    """
    if model is None and not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Trained churn model not found: {MODEL_PATH}. Run the training module first.")
    try:
        if isinstance(customer_data, dict):
            frame = pd.DataFrame([customer_data])
        elif isinstance(customer_data, pd.DataFrame):
            frame = customer_data.copy()
        else:
            raise TypeError("customer_data must be a dictionary or pandas DataFrame.")

        missing = set(FEATURES) - set(frame.columns)
        if missing:
            raise ValueError(f"Customer data is missing required features: {sorted(missing)}")
        frame = frame[FEATURES].copy()
        valid_categories = {
            "gender": {"Female", "Male", "Other"},
            "plan_type": {"Basic", "Standard", "Premium"},
            "network_quality": {"Poor", "Fair", "Good"},
        }
        for column, allowed in valid_categories.items():
            invalid = set(frame[column].dropna().astype(str).unique()) - allowed
            if frame[column].isna().any() or invalid:
                raise ValueError(f"'{column}' contains invalid values. Allowed values: {sorted(allowed)}.")

        for column, (minimum, maximum) in NUMERIC_RANGES.items():
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            if frame[column].isna().any() or not frame[column].between(minimum, maximum).all():
                raise ValueError(f"'{column}' must be a number between {minimum} and {maximum}.")
        if model is None:
            model = joblib.load(MODEL_PATH)
        predictions = model.predict(frame)
        positive_class_index = list(model.named_steps["classifier"].classes_).index(1)
        probabilities = model.predict_proba(frame)[:, positive_class_index]
        results = []
        for label, probability in zip(predictions, probabilities):
            results.append({
                "prediction": "Yes" if int(label) == 1 else "No",
                "probability": float(probability),
            })
        return results[0] if len(results) == 1 else results
    except Exception as error:
        raise RuntimeError(f"Could not predict customer churn: {error}") from error


def run_churn_prediction():
    """Train, evaluate, save artifacts, reload, and verify a sample prediction."""
    if not ORIGINAL_PATH.is_file():
        raise FileNotFoundError(f"Original cleaned dataset not found: {ORIGINAL_PATH}")
    if not SYNTHETIC_PATH.is_file():
        raise FileNotFoundError(f"Synthetic dataset not found: {SYNTHETIC_PATH}")

    original = pd.read_csv(ORIGINAL_PATH)
    synthetic = pd.read_csv(SYNTHETIC_PATH)
    print("Original cleaned dataset shape:", original.shape)
    print("Synthetic dataset shape:", synthetic.shape)
    _validate_dataset(original, "Original")
    _validate_dataset(synthetic, "Synthetic")

    # Encode the target and keep original row IDs alongside each split so we
    # can verify that no customer appears in both training and testing data.
    labels = original[TARGET].map(TARGET_MAP).astype(int)
    row_indices = original.index
    train_indices, test_indices = train_test_split(
        row_indices,
        test_size=0.20,
        random_state=42,
        stratify=labels,
    )
    training_ids = set(original.loc[train_indices, "customer_id"].astype(str))
    testing_ids = set(original.loc[test_indices, "customer_id"].astype(str))
    if training_ids & testing_ids:
        raise RuntimeError("Training and testing records overlap.")

    x_train = original.loc[train_indices, FEATURES]
    x_test = original.loc[test_indices, FEATURES]
    y_train = labels.loc[train_indices]
    y_test = labels.loc[test_indices]
    print(f"\nOriginal training records: {len(x_train)}")
    print(f"Original testing records: {len(x_test)}")
    print("Training and testing customer IDs overlap: 0")

    model = _make_pipeline()
    try:
        model.fit(x_train, y_train)
    except Exception as error:
        raise RuntimeError(f"Random Forest model training failed: {error}") from error
    print("\nRandom Forest training completed.")

    original_metrics = _calculate_metrics(model, x_test, y_test, include_roc_auc=True)
    print("\nOriginal held-out test results:")
    for name in ["accuracy", "precision", "recall", "f1_score", "roc_auc"]:
        print(f"{name.replace('_', ' ').title()}: {original_metrics[name]:.4f}")
    print("Confusion matrix [[TN, FP], [FN, TP]]:")
    print(original_metrics["confusion_matrix"])

    # Important limitation: CTGAN was trained on all original rows, including
    # the original test split. This synthetic score is exploratory only.
    aligned_synthetic = _align_synthetic_categories(synthetic)
    synthetic_labels = synthetic[TARGET].map(TARGET_MAP).astype(int)
    synthetic_metrics = _calculate_metrics(
        model,
        aligned_synthetic[FEATURES],
        synthetic_labels,
        include_roc_auc=False,
    )
    print("\nExploratory synthetic dataset results (not independent):")
    for name in ["accuracy", "precision", "recall", "f1_score"]:
        print(f"{name.replace('_', ' ').title()}: {synthetic_metrics[name]:.4f}")
    print("Confusion matrix [[TN, FP], [FN, TP]]:")
    print(synthetic_metrics["confusion_matrix"])
    print("The CTGAN model was trained on the full original dataset, including test records.")
    print("Synthetic evaluation is exploratory and does not measure independent generalization.")

    comparison = pd.DataFrame(
        {
            "Original Test": {key: original_metrics[key] for key in ["accuracy", "precision", "recall", "f1_score"]},
            "Synthetic (exploratory)": {key: synthetic_metrics[key] for key in ["accuracy", "precision", "recall", "f1_score"]},
        }
    )
    comparison.index = ["Accuracy", "Precision", "Recall", "F1 Score"]
    print("\nMetric comparison:")
    print(comparison.round(4).to_string())

    _save_feature_importance(model)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\nSaved model pipeline: {MODEL_PATH.relative_to(PROJECT_ROOT)}")

    metrics_document = {
        "model_name": "RandomForestClassifier",
        "training_records": int(len(x_train)),
        "testing_records": int(len(x_test)),
        "original_test": original_metrics,
        "synthetic_evaluation": {
            **synthetic_metrics,
            "label": "Exploratory only; CTGAN was trained on the full original dataset.",
            "category_alignment": {
                "Prepaid": "Standard (Basic and Standard were combined in Step 5)",
                "Postpaid": "Premium",
                "Average": "Fair",
            },
        },
        "synthetic_evaluation_is_independent": False,
    }
    with METRICS_PATH.open("w", encoding="utf-8") as metrics_file:
        json.dump(metrics_document, metrics_file, indent=2)
    print(f"Saved evaluation metrics: {METRICS_PATH.relative_to(PROJECT_ROOT)}")

    # Reload the saved pipeline and ensure the public prediction function works.
    reloaded_model = joblib.load(MODEL_PATH)
    if not isinstance(reloaded_model, Pipeline):
        raise RuntimeError("Saved churn model did not reload as a scikit-learn pipeline.")
    sample = original.loc[original.index[0], FEATURES].to_dict()
    prediction_result = predict_customer_churn(sample)
    if not isinstance(prediction_result, dict):
        raise RuntimeError("Saved pipeline prediction check returned an unexpected result.")
    if prediction_result["prediction"] not in {"Yes", "No"}:
        raise RuntimeError("Prediction function returned an invalid churn label.")
    if not 0 <= prediction_result["probability"] <= 1:
        raise RuntimeError("Prediction function returned an invalid probability.")
    if not IMPORTANCE_CHART_PATH.is_file() or not METRICS_PATH.is_file():
        raise RuntimeError("One or more evaluation artifacts were not saved.")

    print("\nSaved pipeline reload and prediction check: PASSED")
    print("Sample prediction:", prediction_result)
    print(f"Feature importance chart: {IMPORTANCE_CHART_PATH.relative_to(PROJECT_ROOT)}")
    return metrics_document


def main():
    """Run the workflow and show meaningful errors instead of a long traceback."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        run_churn_prediction()
    except Exception as error:
        print(f"Error: {error}")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()







