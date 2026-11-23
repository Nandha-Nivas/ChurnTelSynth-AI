"""Reusable Plotly charts and comparison helpers for the analytics page."""
import pandas as pd
import plotly.express as px

REQUIRED_COLUMNS = {
    "age", "plan_type", "network_quality", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "customer_tenure", "churn",
}
DATASET_ORIGINAL = "Original Simulated Data"
DATASET_SYNTHETIC = "CTGAN Synthetic Data"


class AnalyticsDataError(ValueError):
    """Raised when a dataset cannot be used by the dashboard."""


def prepare_datasets(original, synthetic):
    """Validate and label both dataframes without modifying the input data."""
    prepared = []
    for name, source in [(DATASET_ORIGINAL, original), (DATASET_SYNTHETIC, synthetic)]:
        if source is None:
            raise AnalyticsDataError(f"{name} is empty.")
        if name == DATASET_ORIGINAL and source.empty:
            raise AnalyticsDataError(f"{name} is empty.")
        missing = REQUIRED_COLUMNS - set(source.columns)
        if missing:
            raise AnalyticsDataError(f"{name} is missing required columns: {sorted(missing)}")
        data = source.copy()
        data["dataset_type"] = name
        if name == DATASET_ORIGINAL:
            # Step 5 standardized model output to these plan names. Reuse the
            # documented mapping so counts can be compared on a common label set.
            data["plan_type"] = data["plan_type"].replace({
                "Basic": "Prepaid", "Standard": "Prepaid", "Premium": "Postpaid"
            })
        for column in ["age", "monthly_recharge", "internet_usage_gb", "call_minutes", "complaints", "customer_tenure"]:
            data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[list(REQUIRED_COLUMNS)].isna().any().any():
            raise AnalyticsDataError(f"{name} contains missing or non-numeric values in dashboard fields.")
        prepared.append(data)
    return prepared[0], prepared[1]


def combine_datasets(original, synthetic):
    """Combine already prepared datasets for side-by-side dashboard views."""
    return pd.concat([original, synthetic], ignore_index=True, sort=False)


def filter_data(data, plan_type="All", network_quality="All", churn="All", age_range=None):
    """Return a filtered copy; an empty result is valid and handled by the UI."""
    filtered = data.copy()
    for column, selected in [
        ("plan_type", plan_type),
        ("network_quality", network_quality),
        ("churn", churn),
    ]:
        if selected != "All":
            filtered = filtered[filtered[column].astype(str) == str(selected)]
    if age_range is not None:
        low, high = age_range
        filtered = filtered[filtered["age"].between(low, high)]
    return filtered.copy()


def churn_distribution(data):
    """Build a pie chart of Yes/No churn counts with percentages."""
    counts = data["churn"].value_counts().reindex(["Yes", "No"], fill_value=0).rename_axis("Churn Status").reset_index(name="Customers")
    return px.pie(
        counts, names="Churn Status", values="Customers",
        title="Customer Churn Distribution",
        color="Churn Status", color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        hole=0.28,
    )


def internet_usage_analysis(data):
    """Build a churn-colored histogram of internet use."""
    return px.histogram(
        data, x="internet_usage_gb", color="churn", nbins=30, barmode="overlay", opacity=0.72,
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        labels={"internet_usage_gb": "Internet Usage (GB)", "count": "Number of Customers", "churn": "Churn Status"},
        title="Internet Usage Distribution",
    )


def monthly_recharge_analysis(data):
    """Build a box plot comparing recharge and churn status."""
    return px.box(
        data, x="churn", y="monthly_recharge", color="churn", points="outliers",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        labels={"churn": "Churn Status", "monthly_recharge": "Monthly Recharge (₹)"},
        title="Monthly Recharge vs Customer Churn",
    )


def plan_type_analysis(data):
    """Build grouped plan counts by churn status."""
    return px.histogram(
        data, x="plan_type", color="churn", barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        labels={"plan_type": "Plan Type", "count": "Customer Count", "churn": "Churn Status"},
        title="Customer Churn by Plan Type",
    )


def complaints_analysis(data):
    """Build a grouped bar chart of complaint counts by churn status."""
    group_columns = ["complaints", "churn"]
    if data["dataset_type"].nunique() > 1:
        group_columns.insert(0, "dataset_type")
    counts = data.groupby(group_columns, observed=True).size().reset_index(name="customer_count")
    figure = px.bar(
        counts, x="complaints", y="customer_count", color="churn", barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        labels={"complaints": "Number of Complaints", "customer_count": "Customer Count", "churn": "Churn Status"},
        title="Customer Complaints vs Churn",
    )
    return figure


def network_quality_analysis(data):
    """Build grouped churn counts using network labels present in the data."""
    group_columns = ["network_quality", "churn"]
    if data["dataset_type"].nunique() > 1:
        group_columns.insert(0, "dataset_type")
    counts = data.groupby(group_columns, observed=True).size().reset_index(name="customer_count")
    return px.bar(
        counts, x="network_quality", y="customer_count", color="churn", barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map={"Yes": "#E45756", "No": "#2474B5"},
        labels={"network_quality": "Network Quality", "customer_count": "Customer Count", "churn": "Churn Status"},
        title="Network Quality vs Customer Churn",
    )


def comparison_summary(original, synthetic):
    """Calculate dataset comparison metrics dynamically."""
    def summarize(data):
        return {
            "Total Customers": int(len(data)),
            "Churn Percentage": float(data["churn"].eq("Yes").mean() * 100),
            "Average Monthly Recharge": float(data["monthly_recharge"].mean()),
            "Average Internet Usage": float(data["internet_usage_gb"].mean()),
            "Average Call Minutes": float(data["call_minutes"].mean()),
            "Average Complaints": float(data["complaints"].mean()),
            "Average Customer Tenure": float(data["customer_tenure"].mean()),
        }
    return pd.DataFrame({DATASET_ORIGINAL: summarize(original), DATASET_SYNTHETIC: summarize(synthetic)})


def churn_rate_comparison(original, synthetic):
    """Plot churn percentage for original and synthetic data."""
    rows = []
    for name, data in [(DATASET_ORIGINAL, original), (DATASET_SYNTHETIC, synthetic)]:
        rows.append({"Dataset": name, "Churn Percentage": data["churn"].eq("Yes").mean() * 100})
    return px.bar(rows, x="Dataset", y="Churn Percentage", color="Dataset", text_auto=".1f", title="Churn Rate Comparison", color_discrete_map={DATASET_ORIGINAL: "#46515C", DATASET_SYNTHETIC: "#2474B5"})


def recharge_comparison(original, synthetic):
    """Plot monthly recharge distributions for both datasets."""
    data = pd.concat([original, synthetic], ignore_index=True)
    return px.box(data, x="dataset_type", y="monthly_recharge", color="dataset_type", points="outliers", title="Monthly Recharge Distribution Comparison", labels={"dataset_type": "Dataset", "monthly_recharge": "Monthly Recharge (₹)"}, color_discrete_map={DATASET_ORIGINAL: "#46515C", DATASET_SYNTHETIC: "#2474B5"})


def usage_comparison(original, synthetic):
    """Plot internet usage distributions for both datasets."""
    data = pd.concat([original, synthetic], ignore_index=True)
    return px.histogram(data, x="internet_usage_gb", color="dataset_type", barmode="overlay", opacity=0.65, nbins=30, title="Internet Usage Distribution Comparison", labels={"dataset_type": "Dataset", "internet_usage_gb": "Internet Usage (GB)", "count": "Customer Count"}, color_discrete_map={DATASET_ORIGINAL: "#46515C", DATASET_SYNTHETIC: "#2474B5"})


def network_quality_comparison(original, synthetic):
    """Compare network-quality counts without merging distinct labels."""
    data = pd.concat([original, synthetic], ignore_index=True)
    counts = data.groupby(["dataset_type", "network_quality"], observed=True).size().reset_index(name="customer_count")
    return px.bar(counts, x="network_quality", y="customer_count", color="dataset_type", barmode="group", title="Network Quality Distribution Comparison", labels={"dataset_type": "Dataset", "network_quality": "Network Quality", "customer_count": "Customer Count"}, color_discrete_map={DATASET_ORIGINAL: "#46515C", DATASET_SYNTHETIC: "#2474B5"})
