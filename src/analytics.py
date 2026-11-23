"""Realistic, user-friendly Plotly charts and comparison helpers for the Analytics Dashboard.

Clean human-readable labels, smooth spline curves, rounded bars, direct value
annotations, and clear telecom tiers instead of raw academic histograms/boxplots.
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

REQUIRED_COLUMNS = {
    "age", "plan_type", "network_quality", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "customer_tenure", "churn",
}
DATASET_ORIGINAL = "Original Simulated Data"
DATASET_SYNTHETIC = "CTGAN Synthetic Data"

CHURN_COLORS = {"Yes": "#E07A5F", "No": "#5BA8A0"}
STATUS_COLORS = {"Churned": "#E07A5F", "Retained": "#5BA8A0"}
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
    """Clean modern donut chart showing Retained vs Churned subscribers with center KPI."""
    retained = int(data["churn"].eq("No").sum())
    churned = int(data["churn"].eq("Yes").sum())
    total = max(retained + churned, 1)
    churn_pct = churned / total * 100

    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Retained", "Churned"],
                values=[retained, churned],
                hole=0.62,
                marker=dict(colors=["#5BA8A0", "#E07A5F"], line=dict(color="#252320", width=3)),
                textinfo="percent",
                textfont=dict(color="#1B1A18", size=12.5, family="DM Sans"),
                hovertemplate="<b>%{label}</b><br>Subscribers: %{value:,}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title="Overall Subscriber Retention vs Churn",
        height=355,
        annotations=[
            dict(
                text=f"<b>{churn_pct:.1f}%</b><br><span style='font-size:11px;color:#CFC7BA'>Churn Rate</span>",
                x=0.5,
                y=0.5,
                font=dict(size=22, color="#FFFFFF", family="Fraunces, Georgia, serif"),
                showarrow=False,
            )
        ],
    )
    return fig


def plan_type_analysis(data):
    """Clean grouped bar chart comparing Retained vs Churned subscribers by Plan Type."""
    frame = data.copy()
    frame["Status"] = frame["churn"].map({"No": "Retained", "Yes": "Churned"})
    grouped = frame.groupby(["plan_type", "Status"], observed=True).size().reset_index(name="Subscribers")
    fig = px.bar(
        grouped,
        x="plan_type",
        y="Subscribers",
        color="Status",
        barmode="group",
        text_auto=",",
        title="Subscribers by Plan Type",
        color_discrete_map=STATUS_COLORS,
        labels={"plan_type": "Plan Type", "Subscribers": "Subscribers"},
    )
    fig.update_traces(marker_cornerradius=8, textposition="outside", textfont=dict(color="#E5DFD5", size=11))
    fig.update_layout(height=355, bargap=0.30, bargroupgap=0.12)
    return fig


def internet_usage_analysis(data):
    """Smooth, realistic spline area chart of Retained vs Churned subscribers across clean GB usage tiers."""
    bins = [-0.1, 20, 40, 60, 80, 100, 155]
    labels = ["0–20 GB", "20–40 GB", "40–60 GB", "60–80 GB", "80–100 GB", "100+ GB"]
    frame = data[["internet_usage_gb", "churn"]].copy()
    frame["Tier"] = pd.cut(frame["internet_usage_gb"], bins=bins, labels=labels)

    summary = (
        frame.groupby(["Tier", "churn"], observed=False)
        .size()
        .unstack(fill_value=0)
        .reindex(labels, fill_value=0)
    )
    retained = summary.get("No", pd.Series(0, index=labels))
    churned = summary.get("Yes", pd.Series(0, index=labels))

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=retained.values,
            name="Retained",
            mode="lines+markers",
            line=dict(color="#5BA8A0", width=2.8, shape="spline"),
            marker=dict(size=7, color="#5BA8A0", line=dict(color="#252320", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(91, 168, 160, 0.16)",
            hovertemplate="<b>%{x}</b><br>Retained: %{y:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=churned.values,
            name="Churned",
            mode="lines+markers",
            line=dict(color="#E07A5F", width=2.8, shape="spline"),
            marker=dict(size=7, color="#E07A5F", line=dict(color="#252320", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(224, 122, 95, 0.18)",
            hovertemplate="<b>%{x}</b><br>Churned: %{y:,}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Internet Usage Trend (Retained vs Churned)",
        xaxis_title="Monthly Data Usage Tier",
        yaxis_title="Subscribers",
        height=355,
        hovermode="x unified",
    )
    return fig


def monthly_recharge_analysis(data):
    """User-friendly Churn Rate (%) across clear Monthly Recharge tiers (₹)."""
    bins = [0, 349, 549, 799, 2000]
    labels = ["₹149–349\nBudget", "₹350–549\nStandard", "₹550–799\nPlus", "₹800+\nPremium"]
    frame = data[["monthly_recharge", "churn"]].copy()
    frame["Tier"] = pd.cut(frame["monthly_recharge"], bins=bins, labels=labels)
    grouped = (
        frame.groupby("Tier", observed=False)["churn"]
        .agg(total="size", churned=lambda s: int(s.eq("Yes").sum()))
        .reset_index()
    )
    grouped["Churn Rate (%)"] = np.where(grouped["total"] > 0, grouped["churned"] / grouped["total"] * 100.0, 0.0)

    fig = px.bar(
        grouped,
        x="Tier",
        y="Churn Rate (%)",
        text_auto=".1f",
        color="Churn Rate (%)",
        color_continuous_scale=["#5BA8A0", "#D4B483", "#E07A5F"],
        title="Churn Rate by Monthly Recharge Tier",
        labels={"Tier": "Monthly Recharge Tier", "Churn Rate (%)": "Churn Rate (%)"},
    )
    fig.update_traces(
        marker_cornerradius=8,
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=11.5),
        hovertemplate="<b>%{x}</b><br>Churn Rate: %{y:.1f}%<extra></extra>",
    )
    fig.update_layout(
        height=355,
        bargap=0.35,
        coloraxis_showscale=False,
        yaxis=dict(range=[0, max(float(grouped["Churn Rate (%)"].max()) * 1.25, 35)]),
    )
    return fig


def complaints_analysis(data):
    """Clean trend line showing how Churn Rate (%) escalates with customer complaints."""
    frame = data[["complaints", "churn"]].copy()
    frame["Complaint Bucket"] = frame["complaints"].clip(upper=6)
    grouped = (
        frame.groupby("Complaint Bucket", observed=True)["churn"]
        .agg(total="size", churned=lambda s: int(s.eq("Yes").sum()))
        .reset_index()
    )
    grouped["Churn Rate (%)"] = np.where(grouped["total"] > 0, grouped["churned"] / grouped["total"] * 100.0, 0.0)
    grouped["Label"] = grouped["Complaint Bucket"].apply(lambda x: "6+" if x >= 6 else str(int(x)))

    fig = go.Figure(
        go.Scatter(
            x=grouped["Label"],
            y=grouped["Churn Rate (%)"],
            mode="lines+markers+text",
            text=[f"{v:.0f}%" for v in grouped["Churn Rate (%)"]],
            textposition="top center",
            textfont=dict(color="#FFFFFF", size=11),
            line=dict(color="#E07A5F", width=3, shape="spline"),
            marker=dict(size=9, color="#E2C28E", line=dict(color="#E07A5F", width=2)),
            fill="tozeroy",
            fillcolor="rgba(224, 122, 95, 0.16)",
            hovertemplate="<b>%{x} Complaints</b><br>Churn Rate: %{y:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title="How Customer Complaints Drive Churn Rate",
        xaxis_title="Complaints Logged",
        yaxis_title="Churn Rate (%)",
        height=365,
        yaxis=dict(range=[0, min(115, max(float(grouped["Churn Rate (%)"].max()) * 1.22, 40))]),
    )
    return fig


def network_quality_analysis(data):
    """Clear bar chart of Churn Rate (%) across Poor, Average, and Good network quality."""
    grouped = (
        data.groupby("network_quality", observed=True)["churn"]
        .agg(total="size", churned=lambda s: int(s.eq("Yes").sum()))
        .reset_index()
    )
    grouped["Churn Rate (%)"] = np.where(grouped["total"] > 0, grouped["churned"] / grouped["total"] * 100.0, 0.0)
    order = [q for q in ["Poor", "Average", "Good", "Excellent"] if q in set(grouped["network_quality"])]
    grouped["network_quality"] = pd.Categorical(grouped["network_quality"], categories=order, ordered=True)
    grouped = grouped.sort_values("network_quality")

    color_map = {"Poor": "#E07A5F", "Average": "#D4B483", "Good": "#5BA8A0", "Excellent": "#69BDB4"}
    fig = px.bar(
        grouped,
        x="network_quality",
        y="Churn Rate (%)",
        color="network_quality",
        color_discrete_map=color_map,
        title="Churn Rate by Network Quality",
        labels={"network_quality": "Network Quality", "Churn Rate (%)": "Churn Rate (%)"},
    )
    fig.update_traces(
        marker_cornerradius=8,
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=11.5),
    )
    fig.update_layout(
        height=365,
        bargap=0.38,
        showlegend=False,
        yaxis=dict(range=[0, max(float(grouped["Churn Rate (%)"].max()) * 1.25, 35)]),
    )
    return fig


def churn_risk_gauge(probability: float):
    """Clean, warm-editorial radial churn probability gauge."""
    pct = round(float(probability) * 100.0, 1)
    bar_color = "#E07A5F" if pct >= 60 else ("#D4B483" if pct >= 40 else "#5BA8A0")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=pct,
            number={"suffix": "%", "font": {"size": 42, "color": "#FFFFFF", "family": "Fraunces, Georgia, serif"}},
            title={"text": "ESTIMATED CHURN PROBABILITY", "font": {"size": 11, "color": "#CFC7BA", "family": "JetBrains Mono"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#696258", "tickfont": {"color": "#CFC7BA"}},
                "bar": {"color": bar_color, "thickness": 0.28},
                "bgcolor": "#2E2B27",
                "borderwidth": 1,
                "bordercolor": "#524C44",
                "steps": [
                    {"range": [0, 40], "color": "rgba(91, 168, 160, 0.18)"},
                    {"range": [40, 65], "color": "rgba(212, 180, 131, 0.18)"},
                    {"range": [65, 100], "color": "rgba(224, 122, 95, 0.20)"},
                ],
                "threshold": {"line": {"color": "#FFFFFF", "width": 2}, "thickness": 0.82, "value": 50},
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
    """Compare overall churn rate (%) between Original and Synthetic datasets."""
    rows = []
    for name, data in [(DATASET_ORIGINAL, original), (DATASET_SYNTHETIC, synthetic)]:
        rows.append({"Dataset": name, "Churn Rate (%)": data["churn"].eq("Yes").mean() * 100})
    fig = px.bar(
        rows,
        x="Dataset",
        y="Churn Rate (%)",
        color="Dataset",
        title="Overall Churn Rate Comparison (%)",
        color_discrete_map=DATASET_COLORS,
    )
    fig.update_traces(
        marker_cornerradius=8,
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=12),
    )
    fig.update_layout(height=340, bargap=0.45, showlegend=False, yaxis=dict(range=[0, 48]))
    return fig


def recharge_comparison(original, synthetic):
    """Compare average monthly recharge across plan types for Original vs Synthetic."""
    data = pd.concat([original, synthetic], ignore_index=True)
    grouped = data.groupby(["plan_type", "dataset_type"], observed=True)["monthly_recharge"].mean().reset_index()
    fig = px.bar(
        grouped,
        x="plan_type",
        y="monthly_recharge",
        color="dataset_type",
        barmode="group",
        title="Average Monthly Recharge by Plan (₹)",
        labels={"plan_type": "Plan Type", "monthly_recharge": "Avg Recharge (₹)", "dataset_type": "Dataset"},
        color_discrete_map=DATASET_COLORS,
    )
    fig.update_traces(
        marker_cornerradius=8,
        texttemplate="₹%{y:.0f}",
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=11),
    )
    fig.update_layout(height=340, bargap=0.30, bargroupgap=0.12)
    return fig


def usage_comparison(original, synthetic):
    """Smooth spline comparison of Internet Usage distribution (%) between Original and Synthetic."""
    bins = [-0.1, 20, 40, 60, 80, 100, 155]
    labels = ["0–20 GB", "20–40 GB", "40–60 GB", "60–80 GB", "80–100 GB", "100+ GB"]
    fig = go.Figure()
    for name, df, color, fill in [
        (DATASET_ORIGINAL, original, "#7C98B6", "rgba(124, 152, 182, 0.14)"),
        (DATASET_SYNTHETIC, synthetic, "#D4B483", "rgba(212, 180, 131, 0.16)"),
    ]:
        tiers = pd.cut(df["internet_usage_gb"], bins=bins, labels=labels)
        pct = (tiers.value_counts(normalize=True).reindex(labels, fill_value=0) * 100.0).values
        fig.add_trace(
            go.Scatter(
                x=labels,
                y=pct,
                name=name,
                mode="lines+markers",
                line=dict(color=color, width=2.8, shape="spline"),
                marker=dict(size=7, color=color),
                fill="tozeroy",
                fillcolor=fill,
                hovertemplate=f"<b>{name}</b><br>%{{x}}: %{{y:.1f}}%<extra></extra>",
            )
        )
    fig.update_layout(
        title="Internet Usage Share Comparison (%)",
        xaxis_title="Usage Tier",
        yaxis_title="Share of Subscribers (%)",
        height=340,
        hovermode="x unified",
    )
    return fig


def network_quality_comparison(original, synthetic):
    """Compare Network Quality share (%) between Original and Synthetic datasets."""
    rows = []
    for name, df in [(DATASET_ORIGINAL, original), (DATASET_SYNTHETIC, synthetic)]:
        pct = df["network_quality"].value_counts(normalize=True) * 100.0
        for q, v in pct.items():
            rows.append({"Dataset": name, "Network Quality": q, "Share (%)": float(v)})
    frame = pd.DataFrame(rows)
    fig = px.bar(
        frame,
        x="Network Quality",
        y="Share (%)",
        color="Dataset",
        barmode="group",
        title="Network Quality Mix Comparison (%)",
        color_discrete_map=DATASET_COLORS,
    )
    fig.update_traces(
        marker_cornerradius=8,
        texttemplate="%{y:.1f}%",
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=11),
    )
    fig.update_layout(height=340, bargap=0.30, bargroupgap=0.12)
    return fig
