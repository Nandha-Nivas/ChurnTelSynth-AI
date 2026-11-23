"""Reusable Plotly charts and comparison helpers for the analytics page.

Refined warm-editorial chart styling: rounded bars, high-contrast warm palette
(champagne gold, refined teal, warm coral, cool steel), clean human labels,
and crisp hover cards.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

REQUIRED_COLUMNS = {
    "age", "plan_type", "network_quality", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "customer_tenure", "churn",
}
DATASET_ORIGINAL = "Original Simulated Data"
DATASET_SYNTHETIC = "CTGAN Synthetic Data"

# Balanced, realistic editorial palette with clear visual separation
CHURN_COLORS = {"Yes": "#E07A5F", "No": "#5BA8A0"}
DATASET_COLORS = {DATASET_ORIGINAL: "#7C98B6", DATASET_SYNTHETIC: "#D4B483"}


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
            data["plan_type"] = data["plan_type"].replace({
                "Basic": "Prepaid", "Standard": "Prepaid", "Premium": "Postpaid",
            })
            data["network_quality"] = data["network_quality"].replace({
                "Fair": "Average",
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
    """Build a modern donut chart of Yes/No churn counts with percentages."""
    counts = (
        data["churn"]
        .value_counts()
        .reindex(["Yes", "No"], fill_value=0)
        .rename_axis("Churn Status")
        .reset_index(name="Customers")
    )
    fig = px.pie(
        counts,
        names="Churn Status",
        values="Customers",
        title="Customer Churn Distribution",
        color="Churn Status",
        color_discrete_map=CHURN_COLORS,
        hole=0.54,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(color="#1A1917", size=12),
        marker=dict(line=dict(color="#24221F", width=3)),
    )
    return fig


def internet_usage_analysis(data):
    """Build a churn-colored histogram of internet use."""
    fig = px.histogram(
        data,
        x="internet_usage_gb",
        color="churn",
        nbins=28,
        barmode="overlay",
        opacity=0.78,
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map=CHURN_COLORS,
        labels={"internet_usage_gb": "Internet Usage (GB)", "count": "Customers", "churn": "Churn"},
        title="Internet Usage Distribution",
    )
    fig.update_traces(marker_line_width=0.5, marker_line_color="rgba(26,25,23,0.45)")
    return fig


def monthly_recharge_analysis(data):
    """Build a clean violin/box plot comparing recharge and churn status."""
    fig = px.box(
        data,
        x="churn",
        y="monthly_recharge",
        color="churn",
        points="outliers",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map=CHURN_COLORS,
        labels={"churn": "Churn Status", "monthly_recharge": "Monthly Recharge (₹)"},
        title="Monthly Recharge vs Customer Churn",
    )
    fig.update_traces(line_width=1.6, marker=dict(size=4, opacity=0.65))
    return fig


def plan_type_analysis(data):
    """Build grouped plan counts by churn status with rounded modern bars."""
    fig = px.histogram(
        data,
        x="plan_type",
        color="churn",
        barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map=CHURN_COLORS,
        labels={"plan_type": "Plan Type", "count": "Customers", "churn": "Churn"},
        title="Customer Churn by Plan Type",
    )
    fig.update_traces(marker_cornerradius=7)
    fig.update_layout(bargap=0.26, bargroupgap=0.10)
    return fig


def complaints_analysis(data):
    """Build a grouped bar chart of complaint counts by churn status."""
    group_columns = ["complaints", "churn"]
    if data["dataset_type"].nunique() > 1:
        group_columns.insert(0, "dataset_type")
    counts = data.groupby(group_columns, observed=True).size().reset_index(name="customer_count")
    fig = px.bar(
        counts,
        x="complaints",
        y="customer_count",
        color="churn",
        barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map=CHURN_COLORS,
        labels={"complaints": "Number of Complaints", "customer_count": "Customers", "churn": "Churn"},
        title="Customer Complaints vs Churn",
    )
    fig.update_traces(marker_cornerradius=6)
    fig.update_layout(bargap=0.22, bargroupgap=0.08)
    return fig


def network_quality_analysis(data):
    """Build grouped churn counts using network labels present in the data."""
    group_columns = ["network_quality", "churn"]
    if data["dataset_type"].nunique() > 1:
        group_columns.insert(0, "dataset_type")
    counts = data.groupby(group_columns, observed=True).size().reset_index(name="customer_count")
    fig = px.bar(
        counts,
        x="network_quality",
        y="customer_count",
        color="churn",
        barmode="group",
        facet_col="dataset_type" if data["dataset_type"].nunique() > 1 else None,
        color_discrete_map=CHURN_COLORS,
        labels={"network_quality": "Network Quality", "customer_count": "Customers", "churn": "Churn"},
        title="Network Quality vs Customer Churn",
    )
    fig.update_traces(marker_cornerradius=7)
    fig.update_layout(bargap=0.26, bargroupgap=0.10)
    return fig


def churn_risk_gauge(probability: float):
    """Build a clean, warm-editorial radial churn probability gauge."""
    pct = round(float(probability) * 100.0, 1)
    bar_color = "#E07A5F" if pct >= 60 else ("#D4B483" if pct >= 40 else "#5BA8A0")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=pct,
            number={"suffix": "%", "font": {"size": 42, "color": "#F7F3EC", "family": "Fraunces, Georgia, serif"}},
            title={"text": "ESTIMATED CHURN PROBABILITY", "font": {"size": 11, "color": "#B8B0A4", "family": "JetBrains Mono"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#544F47", "tickfont": {"color": "#B8B0A4"}},
                "bar": {"color": bar_color, "thickness": 0.28},
                "bgcolor": "#2B2824",
                "borderwidth": 1,
                "bordercolor": "#423E38",
                "steps": [
                    {"range": [0, 40], "color": "rgba(91, 168, 160, 0.16)"},
                    {"range": [40, 65], "color": "rgba(212, 180, 131, 0.16)"},
                    {"range": [65, 100], "color": "rgba(224, 122, 95, 0.18)"},
                ],
                "threshold": {"line": {"color": "#F7F3EC", "width": 2}, "thickness": 0.82, "value": 50},
            },
        )
    )
    fig.update_layout(height=275, margin=dict(l=24, r=24, t=54, b=12))
    return fig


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
    fig = px.bar(
        rows,
        x="Dataset",
        y="Churn Percentage",
        color="Dataset",
        text_auto=".1f",
        title="Churn Rate Comparison (%)",
        color_discrete_map=DATASET_COLORS,
    )
    fig.update_traces(marker_cornerradius=8, textposition="outside", textfont=dict(color="#F7F3EC"))
    fig.update_layout(bargap=0.45, showlegend=False)
    return fig


def recharge_comparison(original, synthetic):
    """Plot monthly recharge distributions for both datasets."""
    data = pd.concat([original, synthetic], ignore_index=True)
    return px.box(
        data,
        x="dataset_type",
        y="monthly_recharge",
        color="dataset_type",
        points="outliers",
        title="Monthly Recharge Distribution Comparison",
        labels={"dataset_type": "Dataset", "monthly_recharge": "Monthly Recharge (₹)"},
        color_discrete_map=DATASET_COLORS,
    )


def usage_comparison(original, synthetic):
    """Plot internet usage distributions for both datasets."""
    data = pd.concat([original, synthetic], ignore_index=True)
    return px.histogram(
        data,
        x="internet_usage_gb",
        color="dataset_type",
        barmode="overlay",
        opacity=0.72,
        nbins=28,
        title="Internet Usage Distribution Comparison",
        labels={"dataset_type": "Dataset", "internet_usage_gb": "Internet Usage (GB)", "count": "Customers"},
        color_discrete_map=DATASET_COLORS,
    )


def network_quality_comparison(original, synthetic):
    """Compare network-quality counts across datasets."""
    data = pd.concat([original, synthetic], ignore_index=True)
    counts = data.groupby(["dataset_type", "network_quality"], observed=True).size().reset_index(name="customer_count")
    fig = px.bar(
        counts,
        x="network_quality",
        y="customer_count",
        color="dataset_type",
        barmode="group",
        title="Network Quality Distribution Comparison",
        labels={"dataset_type": "Dataset", "network_quality": "Network Quality", "customer_count": "Customers"},
        color_discrete_map=DATASET_COLORS,
    )
    fig.update_traces(marker_cornerradius=7)
    fig.update_layout(bargap=0.26, bargroupgap=0.10)
    return fig
