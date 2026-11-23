"""Compare original simulated telecom data with CTGAN-generated data.

Run from the project folder with: python -m src.evaluation
This module reads existing files only. It never trains models or edits datasets.
"""
from datetime import date
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import ks_2samp

from src.schema import NUMERIC_RANGES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_cleaned.csv"
SYNTHETIC_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
PREDICTION_METRICS_PATH = PROJECT_ROOT / "models" / "churn_metrics.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "synthetic_quality_report.json"

NUMERICAL_COLUMNS = [
    "age", "monthly_recharge", "internet_usage_gb", "call_minutes",
    "complaints", "customer_tenure", "payment_delay_days", "customer_support_calls",
]
CATEGORICAL_COLUMNS = ["gender", "plan_type", "network_quality", "churn"]
REQUIRED_COLUMNS = ["customer_id", *NUMERICAL_COLUMNS, *CATEGORICAL_COLUMNS]
NUMERICAL_RANGES = NUMERIC_RANGES
RAW_CATEGORIES = {
    "gender": {"original": {"Male", "Female", "Other"}, "synthetic": {"Male", "Female", "Other"}},
    "plan_type": {"original": {"Basic", "Standard", "Premium"}, "synthetic": {"Prepaid", "Postpaid"}},
    "network_quality": {"original": {"Poor", "Fair", "Good"}, "synthetic": {"Poor", "Average", "Good"}},
    "churn": {"original": {"Yes", "No"}, "synthetic": {"Yes", "No"}},
}
PLAN_MAPPING = {"Basic": "Prepaid", "Standard": "Prepaid", "Premium": "Postpaid"}
NETWORK_MAPPING = {"Fair": "Average"}
DATASET_NAMES = {"original": "Original Simulated Data", "synthetic": "CTGAN Synthetic Data"}


class EvaluationDataError(ValueError):
    """Raised when an evaluation input is missing or has an incompatible schema."""


def load_evaluation_inputs(original_path=ORIGINAL_PATH, synthetic_path=SYNTHETIC_PATH, metrics_path=PREDICTION_METRICS_PATH):
    """Load existing dataset and prediction metric files with clear errors."""
    for path in [Path(original_path), Path(synthetic_path), Path(metrics_path)]:
        if not path.is_file():
            raise FileNotFoundError(f"Required evaluation file is missing: {path}")
    try:
        original = pd.read_csv(original_path)
        synthetic = pd.read_csv(synthetic_path)
        with Path(metrics_path).open("r", encoding="utf-8") as metrics_file:
            prediction_metrics = json.load(metrics_file)
    except (pd.errors.ParserError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EvaluationDataError(f"Could not read an evaluation input: {error}") from error
    return original, synthetic, prediction_metrics


def validate_and_convert(data, dataset_key):
    """Check dataset structure and numeric types without changing the source."""
    if data.empty:
        raise EvaluationDataError(f"{DATASET_NAMES[dataset_key]} contains no records.")
    missing = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing:
        raise EvaluationDataError(f"{DATASET_NAMES[dataset_key]} is missing columns: {missing}")

    converted = data[REQUIRED_COLUMNS].copy()
    conversion_failures = {}
    for column in NUMERICAL_COLUMNS:
        values = pd.to_numeric(converted[column], errors="coerce")
        conversion_failures[column] = int((values.isna() & converted[column].notna()).sum())
        converted[column] = values
    if converted.isna().any().any():
        missing_counts = converted.isna().sum()
        columns_with_missing = missing_counts[missing_counts > 0].to_dict()
        raise EvaluationDataError(f"{DATASET_NAMES[dataset_key]} has missing or non-numeric evaluation values: {columns_with_missing}")
    if converted["customer_id"].astype(str).str.strip().eq("").any():
        raise EvaluationDataError(f"{DATASET_NAMES[dataset_key]} contains blank customer IDs.")
    return converted, conversion_failures


def normalize_comparison_categories(original, synthetic):
    """Apply only documented category mappings to copies for fair comparison."""
    normalized = {"original": original.copy(), "synthetic": synthetic.copy()}
    raw_categories = {}
    normalization_notes = []
    for dataset_key, frame in normalized.items():
        raw_categories[dataset_key] = {
            column: sorted(frame[column].astype(str).unique().tolist()) for column in CATEGORICAL_COLUMNS
        }

    normalized["original"]["plan_type"] = normalized["original"]["plan_type"].replace(PLAN_MAPPING)
    normalization_notes.append("Plan labels: Basic and Standard -> Prepaid; Premium -> Postpaid.")
    normalized["original"]["network_quality"] = normalized["original"]["network_quality"].replace(NETWORK_MAPPING)
    normalization_notes.append("Network labels: original Fair -> Average; synthetic Average stays Average.")

    unknown_categories = {}
    for dataset_key, frame in normalized.items():
        for column, allowed in {
            "gender": {"Male", "Female", "Other"},
            "plan_type": {"Prepaid", "Postpaid"},
            "network_quality": {"Poor", "Average", "Good", "Excellent"},
            "churn": {"Yes", "No"},
        }.items():
            found = set(frame[column].astype(str).unique())
            invalid = sorted(found - allowed)
            if invalid:
                unknown_categories[f"{dataset_key}.{column}"] = invalid
    return normalized, raw_categories, normalization_notes, unknown_categories


def numerical_comparison(original, synthetic):
    """Calculate summary statistics and mean differences for numeric columns."""
    result = {}
    rows = []
    for column in NUMERICAL_COLUMNS:
        original_stats = original[column].agg(["mean", "median", "std", "min", "max"]).to_dict()
        synthetic_stats = synthetic[column].agg(["mean", "median", "std", "min", "max"]).to_dict()
        original_mean = float(original_stats["mean"])
        synthetic_mean = float(synthetic_stats["mean"])
        absolute_difference = abs(synthetic_mean - original_mean)
        relative_difference = (absolute_difference / abs(original_mean) * 100) if original_mean != 0 else None
        result[column] = {
            "original": {key: float(value) for key, value in original_stats.items()},
            "synthetic": {key: float(value) for key, value in synthetic_stats.items()},
            "absolute_mean_difference": float(absolute_difference),
            "relative_mean_difference_percent": None if relative_difference is None else float(relative_difference),
        }
        rows.append({
            "Feature": column,
            "Original Mean": original_mean,
            "Synthetic Mean": synthetic_mean,
            "Absolute Mean Difference": float(absolute_difference),
            "Relative Mean Difference (%)": None if relative_difference is None else float(relative_difference),
            "Original Median": float(original_stats["median"]),
            "Synthetic Median": float(synthetic_stats["median"]),
            "Original Std": float(original_stats["std"]),
            "Synthetic Std": float(synthetic_stats["std"]),
            "Original Min": float(original_stats["min"]),
            "Synthetic Min": float(synthetic_stats["min"]),
            "Original Max": float(original_stats["max"]),
            "Synthetic Max": float(synthetic_stats["max"]),
        })
    return result, pd.DataFrame(rows)


def ks_comparison(original, synthetic):
    """Calculate two-sample Kolmogorov-Smirnov statistics for numeric fields."""
    result = {}
    for column in NUMERICAL_COLUMNS:
        test = ks_2samp(original[column].to_numpy(), synthetic[column].to_numpy())
        result[column] = {"statistic": float(test.statistic), "p_value": float(test.pvalue)}
    return result


def categorical_comparison(original, synthetic):
    """Calculate category percentages and Total Variation Distance values."""
    distributions = {}
    tvd_values = {}
    rows = []
    for column in CATEGORICAL_COLUMNS:
        original_pct = original[column].astype(str).value_counts(normalize=True) * 100
        synthetic_pct = synthetic[column].astype(str).value_counts(normalize=True) * 100
        categories = sorted(set(original_pct.index) | set(synthetic_pct.index))
        original_values = {category: float(original_pct.get(category, 0.0)) for category in categories}
        synthetic_values = {category: float(synthetic_pct.get(category, 0.0)) for category in categories}
        # TVD is half the sum of absolute probability differences (percent units converted to proportions).
        tvd = 0.5 * sum(abs(original_values[key] - synthetic_values[key]) / 100 for key in categories)
        distributions[column] = {"original_percent": original_values, "synthetic_percent": synthetic_values}
        tvd_values[column] = float(tvd)
        rows.append({"Feature": column, "TVD": float(tvd)})
    return distributions, tvd_values, pd.DataFrame(rows)


def correlation_comparison(original, synthetic):
    """Compare Pearson correlation matrices and average upper-triangle error."""
    original_corr = original[NUMERICAL_COLUMNS].corr(method="pearson")
    synthetic_corr = synthetic[NUMERICAL_COLUMNS].corr(method="pearson")
    differences = []
    for row in range(len(NUMERICAL_COLUMNS)):
        for column in range(row + 1, len(NUMERICAL_COLUMNS)):
            first = original_corr.iloc[row, column]
            second = synthetic_corr.iloc[row, column]
            if np.isfinite(first) and np.isfinite(second):
                differences.append(abs(float(first) - float(second)))
    average_difference = float(np.mean(differences)) if differences else None
    return original_corr, synthetic_corr, average_difference, len(differences)


def churn_comparison(original, synthetic):
    """Compare overall churn and churn rates within important groups."""
    result = {}
    overall_rows = []
    for key, data in [("original", original), ("synthetic", synthetic)]:
        percentage = float(data["churn"].eq("Yes").mean() * 100)
        result[key] = {
            "yes_count": int(data["churn"].eq("Yes").sum()),
            "no_count": int(data["churn"].eq("No").sum()),
            "churn_percentage": percentage,
        }
        overall_rows.append({"Dataset": DATASET_NAMES[key], "Churn Percentage": percentage})

    result["absolute_percentage_point_difference"] = abs(
        result["original"]["churn_percentage"] - result["synthetic"]["churn_percentage"]
    )
    group_rates = {}
    for column in ["plan_type", "network_quality", "complaints"]:
        records = []
        for key, data in [("original", original), ("synthetic", synthetic)]:
            grouped = data.groupby(column, dropna=False)["churn"].agg(
                customers="size", churn_yes=lambda values: values.eq("Yes").sum()
            )
            for category, row in grouped.iterrows():
                records.append({
                    "Dataset": DATASET_NAMES[key],
                    "Group": category.item() if isinstance(category, np.generic) else category,
                    "Customers": int(row["customers"]),
                    "Churn Yes": int(row["churn_yes"]),
                    "Churn Percentage": float(row["churn_yes"] / row["customers"] * 100),
                })
        group_rates[column] = records
    return result, pd.DataFrame(overall_rows), group_rates


def quality_checks(original_raw, synthetic_raw, original, synthetic, conversion_failures, unknown_categories):
    """Summarize current dataset checks; do not reuse historical clipping counts."""
    def checks(raw, checked, key):
        numerical_out_of_range = {
            column: int((~checked[column].between(*bounds)).sum())
            for column, bounds in NUMERICAL_RANGES.items()
        }
        bad_categories = {}
        for column, raw_allowed in RAW_CATEGORIES.items():
            invalid = sorted(set(raw[column].astype(str).unique()) - raw_allowed[key])
            bad_categories[column] = invalid
        return {
            "records": int(len(raw)),
            "columns": int(len(raw.columns)),
            "missing_values": int(raw.isna().sum().sum()),
            "duplicate_customer_ids": int(raw["customer_id"].duplicated().sum()),
            "blank_customer_ids": int(raw["customer_id"].astype(str).str.strip().eq("").sum()),
            "required_columns_present": sorted(set(REQUIRED_COLUMNS) - set(raw.columns)) == [],
            "column_names_consistent": set(original_raw.columns) == set(synthetic_raw.columns),
            "column_order_matches": original_raw.columns.tolist() == synthetic_raw.columns.tolist(),
            "data_types": {column: str(raw[column].dtype) for column in raw.columns},
            "numeric_columns_convertible": all(value == 0 for value in conversion_failures[key].values()),
            "categorical_columns_are_text": all(
                pd.api.types.is_string_dtype(raw[column].dtype) or raw[column].dtype == object
                for column in CATEGORICAL_COLUMNS
            ),
            "numerical_conversion_failures": conversion_failures[key],
            "out_of_range_values_by_column": numerical_out_of_range,
            "invalid_categories_by_column": bad_categories,
            "valid_churn_labels": set(raw["churn"].astype(str).unique()).issubset({"Yes", "No"}),
        }

    return {
        "original": checks(original_raw, original, "original"),
        "synthetic": checks(synthetic_raw, synthetic, "synthetic"),
        "unrecognized_normalized_categories": unknown_categories,
        "historical_clipping_corrections": {
            "available": False,
            "message": "The pre-clipping CTGAN outputs or correction logs are not available. Historical correction counts were not assumed to describe the current CSV.",
        },
    }


def compare_prediction_metrics(metrics):
    """Read existing model evaluation metrics and calculate signed differences."""
    if "original_test" not in metrics or "synthetic_evaluation" not in metrics:
        raise EvaluationDataError("Prediction metrics JSON lacks original_test or synthetic_evaluation results.")
    original_metrics = metrics["original_test"]
    synthetic_metrics = metrics["synthetic_evaluation"]
    result = {}
    for metric in ["accuracy", "precision", "recall", "f1_score"]:
        if metric not in original_metrics or metric not in synthetic_metrics:
            raise EvaluationDataError(f"Prediction metrics JSON is missing '{metric}'.")
        result[metric] = {
            "original_test": float(original_metrics[metric]),
            "synthetic_exploratory": float(synthetic_metrics[metric]),
            "synthetic_minus_original": float(synthetic_metrics[metric] - original_metrics[metric]),
        }
    result["roc_auc"] = float(original_metrics["roc_auc"]) if "roc_auc" in original_metrics else None
    result["independent_synthetic_evaluation"] = bool(metrics.get("synthetic_evaluation_is_independent", False))
    result["synthetic_evaluation_note"] = synthetic_metrics.get("label", "Exploratory evaluation only.")
    return result


def evaluate_datasets(original_raw, synthetic_raw, prediction_metrics):
    """Create a JSON-ready report and tables from supplied existing data."""
    original, original_conversion = validate_and_convert(original_raw, "original")
    synthetic, synthetic_conversion = validate_and_convert(synthetic_raw, "synthetic")
    normalized, raw_categories, normalization_notes, unknown_categories = normalize_comparison_categories(original, synthetic)
    original_comp = normalized["original"]
    synthetic_comp = normalized["synthetic"]

    numerical_stats, numerical_table = numerical_comparison(original_comp, synthetic_comp)
    ks = ks_comparison(original_comp, synthetic_comp)
    categorical_distributions, tvd_values, tvd_table = categorical_comparison(original_comp, synthetic_comp)
    corr_original, corr_synthetic, corr_difference, corr_pairs = correlation_comparison(original_comp, synthetic_comp)
    churn_result, churn_table, churn_group_rates = churn_comparison(original_comp, synthetic_comp)
    metrics_comparison = compare_prediction_metrics(prediction_metrics)
    validation = quality_checks(
        original_raw, synthetic_raw, original, synthetic,
        {"original": original_conversion, "synthetic": synthetic_conversion}, unknown_categories,
    )

    return {
        "evaluation_date": date.today().isoformat(),
        "dataset_sizes": {
            "original_simulated_data": int(len(original_raw)),
            "ctgan_synthetic_data": int(len(synthetic_raw)),
        },
        "dataset_column_counts": {
            "original_simulated_data": int(len(original_raw.columns)),
            "ctgan_synthetic_data": int(len(synthetic_raw.columns)),
        },
        "raw_categorical_values": raw_categories,
        "category_normalization": normalization_notes,
        "numerical_features": NUMERICAL_COLUMNS,
        "numerical_statistics": numerical_stats,
        "ks_statistics": ks,
        "ks_interpretation": "Smaller KS statistics generally indicate more similar empirical distributions; they do not prove real-world realism.",
        "categorical_features": CATEGORICAL_COLUMNS,
        "categorical_distributions": categorical_distributions,
        "categorical_tvd": tvd_values,
        "tvd_interpretation": "TVD is between 0 and 1. Zero means identical category proportions; larger values mean greater differences.",
        "correlation_comparison": {
            "method": "Pearson",
            "original_matrix": corr_original.to_dict(),
            "synthetic_matrix": corr_synthetic.to_dict(),
            "average_absolute_difference_excluding_diagonal": corr_difference,
            "off_diagonal_pairs_compared": corr_pairs,
            "interpretation": "Correlation comparison measures linear relationships only.",
        },
        "churn_distribution": churn_result,
        "churn_rates_by_group": churn_group_rates,
        "prediction_metric_comparison": metrics_comparison,
        "possible_performance_difference_explanations": [
            "The original and synthetic feature distributions differ.",
            "Feature relationships learned by CTGAN may differ from those in the simulated source data.",
            "Step 5 category mappings combine Basic and Standard plans into Prepaid and Fair network into Average.",
            "Numerical clipping during synthetic generation can change distributions; current pre-clipping values are unavailable.",
            "CTGAN training limitations and finite data may affect generated patterns.",
        ],
        "validation_results": validation,
        "limitations": [
            "The original dataset was simulated using Python rules and is not real telecom data.",
            "KS statistics, TVD, and correlation differences describe this dataset pair only; they do not prove real-world realism.",
            "The CTGAN model was trained on the full original dataset, including records later used in the Random Forest test split.",
            "Synthetic prediction results are exploratory and are not an independent generalization test.",
            "Synthetic numerical values were clipped during generation; the pre-clipping values and exact current-run correction logs are unavailable, so historical correction counts are not reported as current counts.",
            "Pearson correlation captures linear relationships only.",
            "Category mapping may hide differences between Basic and Standard because those plan labels were combined into Prepaid.",
        ],
    }


def save_report(report, report_path=REPORT_PATH):
    """Write the JSON report and reject non-JSON values such as NaN."""
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2, allow_nan=False)
    return report_path


def load_report(report_path=REPORT_PATH):
    """Load the previously generated JSON report without changing it."""
    report_path = Path(report_path)
    if not report_path.is_file():
        raise FileNotFoundError(f"Evaluation report is missing: {report_path}")
    try:
        with report_path.open("r", encoding="utf-8") as report_file:
            report = json.load(report_file)
    except (json.JSONDecodeError, OSError) as error:
        raise EvaluationDataError(f"Could not read the evaluation report: {error}") from error
    if not isinstance(report, dict) or "ks_statistics" not in report or "categorical_tvd" not in report:
        raise EvaluationDataError("The saved evaluation report is missing required result sections.")
    return report


def _comparison_long_frame(report, column):
    """Convert one categorical comparison into chart-friendly rows."""
    categories = report["categorical_distributions"][column]
    rows = []
    for dataset_key, label in [("original_percent", DATASET_NAMES["original"]), ("synthetic_percent", DATASET_NAMES["synthetic"])]:
        for category, percentage in categories[dataset_key].items():
            rows.append({"Category": category, "Dataset": label, "Percentage": percentage})
    return pd.DataFrame(rows)


def _pretty_label(name: str) -> str:
    """Format snake_case feature names into clean readable axis titles."""
    return name.replace("_", " ").title().replace("Gb", "(GB)")


def build_ks_chart(report):
    """Create a refined, rounded KS statistic bar chart blended with the editorial palette."""
    frame = pd.DataFrame([
        {"Feature": _pretty_label(name), "KS Statistic": value["statistic"]}
        for name, value in report["ks_statistics"].items()
    ]).sort_values("KS Statistic", ascending=True)
    fig = px.bar(
        frame,
        x="KS Statistic",
        y="Feature",
        orientation="h",
        text_auto=".3f",
        title="Numerical Distribution Similarity (KS Statistic · Lower is Closer)",
        color="KS Statistic",
        color_continuous_scale=["#5BA8A0", "#9FB8AD", "#D4B483", "#E07A5F"],
        labels={"Feature": "", "KS Statistic": "KS Distance"},
    )
    fig.update_traces(
        marker_cornerradius=7,
        textposition="outside",
        textfont=dict(color="#F7F3EC", size=11),
        cliponaxis=False,
    )
    fig.update_layout(
        height=390,
        bargap=0.28,
        coloraxis_colorbar=dict(title="KS", thickness=12, len=0.75),
        xaxis=dict(range=[0, max(frame["KS Statistic"].max() * 1.18, 0.36)]),
    )
    return fig


def build_categorical_chart(report, column):
    """Create a grouped percentage chart for one categorical feature with rounded bars."""
    frame = _comparison_long_frame(report, column)
    fig = px.bar(
        frame,
        x="Category",
        y="Percentage",
        color="Dataset",
        barmode="group",
        text_auto=".1f",
        title=f"{_pretty_label(column)} Distribution Comparison (%)",
        color_discrete_map={DATASET_NAMES["original"]: "#7C98B6", DATASET_NAMES["synthetic"]: "#D4B483"},
    )
    fig.update_traces(marker_cornerradius=7, textposition="outside", textfont=dict(color="#F7F3EC", size=10.5))
    fig.update_layout(bargap=0.28, bargroupgap=0.10, yaxis=dict(range=[0, max(frame["Percentage"].max() * 1.18, 20)]))
    return fig


def build_correlation_heatmap(correlation_data, title):
    """Create a refined, annotated Plotly heatmap blended with dark charcoal surfaces."""
    frame = pd.DataFrame(correlation_data)
    pretty_cols = [_pretty_label(str(c)) for c in frame.columns]
    pretty_idx = [_pretty_label(str(i)) for i in frame.index]
    z_vals = frame.to_numpy()
    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=pretty_cols,
            y=pretty_idx,
            zmin=-1,
            zmax=1,
            text=np.round(z_vals, 2),
            texttemplate="%{text}",
            textfont=dict(size=9.5, color="#F7F3EC"),
            colorscale=[
                [0.0, "#4B7B9D"],
                [0.5, "#262420"],
                [1.0, "#D4A373"],
            ],
            colorbar={"title": "r", "thickness": 12},
            xgap=2,
            ygap=2,
        )
    )
    fig.update_layout(title=title, height=430)
    return fig


def build_churn_comparison_chart(report):
    """Create a grouped bar chart comparing Yes/No churn percentages."""
    rows = [
        {"Dataset": DATASET_NAMES[key], "Churn Status": status, "Percentage": count / (report["dataset_sizes"]["original_simulated_data"] if key == "original" else report["dataset_sizes"]["ctgan_synthetic_data"]) * 100}
        for key in ["original", "synthetic"]
        for status, count in [("Yes", report["churn_distribution"][key]["yes_count"]), ("No", report["churn_distribution"][key]["no_count"])]
    ]
    fig = px.bar(
        pd.DataFrame(rows),
        x="Dataset",
        y="Percentage",
        color="Churn Status",
        barmode="group",
        text_auto=".1f",
        title="Churn Distribution Comparison (%)",
        color_discrete_map={"Yes": "#E07A5F", "No": "#5BA8A0"},
        labels={"Percentage": "Customers (%)"},
    )
    fig.update_traces(marker_cornerradius=7, textposition="outside", textfont=dict(color="#F7F3EC"))
    fig.update_layout(bargap=0.35, bargroupgap=0.12, yaxis=dict(range=[0, 88]))
    return fig


def build_churn_group_chart(report, group_column):
    """Plot observed churn percentages by plan, network, or complaint count."""
    frame = pd.DataFrame(report["churn_rates_by_group"][group_column])
    fig = px.bar(
        frame,
        x="Group",
        y="Churn Percentage",
        color="Dataset",
        barmode="group",
        text_auto=".1f",
        title=f"Observed Churn Rate by {_pretty_label(group_column)} (%)",
        color_discrete_map={DATASET_NAMES["original"]: "#7C98B6", DATASET_NAMES["synthetic"]: "#D4B483"},
    )
    fig.update_traces(marker_cornerradius=7, textposition="outside", textfont=dict(color="#F7F3EC", size=10))
    fig.update_layout(bargap=0.25, bargroupgap=0.10, yaxis=dict(range=[0, min(115, max(frame["Churn Percentage"].max() * 1.18, 25))]))
    return fig


def build_prediction_metrics_chart(report):
    """Plot original test and exploratory synthetic prediction metrics."""
    rows = []
    metrics = report["prediction_metric_comparison"]
    for metric in ["accuracy", "precision", "recall", "f1_score"]:
        rows.extend([
            {"Metric": metric.replace("_", " ").title(), "Dataset": "Original Test", "Score": metrics[metric]["original_test"]},
            {"Metric": metric.replace("_", " ").title(), "Dataset": "Synthetic (Exploratory)", "Score": metrics[metric]["synthetic_exploratory"]},
        ])
    fig = px.bar(
        pd.DataFrame(rows),
        x="Metric",
        y="Score",
        color="Dataset",
        barmode="group",
        text_auto=".2f",
        title="Churn Prediction Performance Comparison",
        color_discrete_map={"Original Test": "#7C98B6", "Synthetic (Exploratory)": "#D4B483"},
        range_y=[0, 1.08],
    )
    fig.update_traces(marker_cornerradius=7, textposition="outside", textfont=dict(color="#F7F3EC"))
    fig.update_layout(bargap=0.30, bargroupgap=0.10)
    return fig


def build_numeric_distribution_chart(original, synthetic, column):
    """Plot empirical value distributions for one numerical feature."""
    original_frame = original[[column]].copy()
    original_frame["Dataset"] = DATASET_NAMES["original"]
    synthetic_frame = synthetic[[column]].copy()
    synthetic_frame["Dataset"] = DATASET_NAMES["synthetic"]
    frame = pd.concat([original_frame, synthetic_frame], ignore_index=True)
    fig = px.histogram(
        frame,
        x=column,
        color="Dataset",
        barmode="overlay",
        opacity=0.70,
        nbins=28,
        title=f"{_pretty_label(column)} Distribution Comparison",
        labels={column: _pretty_label(column), "count": "Customers"},
        color_discrete_map={DATASET_NAMES["original"]: "#7C98B6", DATASET_NAMES["synthetic"]: "#D4B483"},
    )
    fig.update_traces(marker_line_width=0.5, marker_line_color="rgba(26,25,23,0.45)")
    return fig


def run_evaluation():
    """Load the saved inputs, evaluate them, save and print the report summary."""
    original_raw, synthetic_raw, prediction_metrics = load_evaluation_inputs()
    report = evaluate_datasets(original_raw, synthetic_raw, prediction_metrics)
    path = save_report(report)
    print("=" * 54)
    print("       SYNTHETIC DATA QUALITY EVALUATION")
    print("=" * 54)
    print(f"Original simulated records: {report['dataset_sizes']['original_simulated_data']}")
    print(f"CTGAN synthetic records: {report['dataset_sizes']['ctgan_synthetic_data']}")
    print("\nNumerical KS statistics:")
    for feature, result in report["ks_statistics"].items():
        print(f"- {feature}: {result['statistic']:.4f}")
    print(f"\nAverage numerical KS statistic: {np.mean([item['statistic'] for item in report['ks_statistics'].values()]):.4f}")
    print("\nCategorical Total Variation Distances:")
    for feature, value in report["categorical_tvd"].items():
        print(f"- {feature}: {value:.4f}")
    corr = report["correlation_comparison"]["average_absolute_difference_excluding_diagonal"]
    print(f"\nAverage absolute correlation difference: {corr:.4f}" if corr is not None else "\nAverage absolute correlation difference: unavailable")
    churn = report["churn_distribution"]
    print(f"Original churn: {churn['original']['churn_percentage']:.2f}%")
    print(f"Synthetic churn: {churn['synthetic']['churn_percentage']:.2f}%")
    print(f"Churn difference: {churn['absolute_percentage_point_difference']:.2f} percentage points")
    print("\nNumerical range violations:")
    for dataset_key in ["original", "synthetic"]:
        invalid = report["validation_results"][dataset_key]["out_of_range_values_by_column"]
        print(f"- {DATASET_NAMES[dataset_key]}: {sum(invalid.values())}")
    print(f"\nQuality report saved to: {path.relative_to(PROJECT_ROOT)}")
    print("=" * 54)
    return report


if __name__ == "__main__":
    run_evaluation()
