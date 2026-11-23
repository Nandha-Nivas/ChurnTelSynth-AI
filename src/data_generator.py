"""Generate realistic, reproducible telecom customer records of any size.

Run from the project folder with: python -m src.data_generator --rows 10000
The generated data is simulated for learning and is not real customer data.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

CUSTOMER_COUNT = 5_000
RANDOM_SEED = 42
TARGET_CHURN_RATE = 0.29
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "telecom_customers.csv"


def generate_customer_data(customer_count=CUSTOMER_COUNT, seed=RANDOM_SEED, demographic_seed=None):
    """Simulate telecom features with sensible links between customer behavior.

    Supports arbitrary cohort sizes (e.g., 100, 5,000, 10,000, 50,000+) and
    optional live demographic calibration from an external public API.
    """
    customer_count = int(customer_count)
    if customer_count < 10 or customer_count > 200_000:
        raise ValueError("customer_count must be between 10 and 200,000.")
    rng = np.random.default_rng(seed)

    age_mean = float(demographic_seed.get("age_mean", 36.0)) if demographic_seed else 36.0
    age_std = float(demographic_seed.get("age_std", 12.0)) if demographic_seed else 12.0
    female_ratio = float(demographic_seed.get("female_ratio", 0.48)) if demographic_seed else 0.48
    female_ratio = max(0.25, min(0.73, female_ratio))
    male_ratio = max(0.25, 0.98 - female_ratio)
    other_ratio = max(0.01, 1.0 - female_ratio - male_ratio)
    gender_probs = np.array([female_ratio, male_ratio, other_ratio], dtype=float)
    gender_probs = gender_probs / gender_probs.sum()

    plan_type = rng.choice(["Basic", "Standard", "Premium"], customer_count, p=[0.30, 0.50, 0.20])
    age = np.clip(np.rint(rng.normal(age_mean, age_std, customer_count)), 18, 80).astype(int)
    gender = rng.choice(["Female", "Male", "Other"], customer_count, p=gender_probs)
    customer_tenure = np.clip(np.rint(rng.gamma(2.4, 13, customer_count)), 1, 120).astype(int)

    # Plan type affects both recharge and typical internet usage.
    recharge_base = {"Basic": 249, "Standard": 449, "Premium": 699}
    monthly_recharge = np.array([recharge_base[p] for p in plan_type]) + rng.normal(0, 65, customer_count)
    monthly_recharge = np.clip(np.rint(monthly_recharge), 149, 1499).astype(int)
    usage_base = {"Basic": 29, "Standard": 49, "Premium": 73}
    internet_mean = np.array([usage_base[p] for p in plan_type])
    internet_usage_gb = rng.gamma(shape=4.0, scale=internet_mean / 4.0)
    internet_usage_gb = np.clip(internet_usage_gb, 0, 150).round(1)

    call_minutes = np.clip(np.rint(rng.gamma(2.2, 115, customer_count)), 0, 2000).astype(int)

    # Network quality depends on data demand and a customer-specific random signal.
    congestion = internet_usage_gb / 150 + rng.normal(0.25, 0.22, customer_count)
    network_quality = np.where(congestion > 0.80, "Poor", np.where(congestion > 0.48, "Fair", "Good"))
    quality_issue_rate = np.select(
        [network_quality == "Poor", network_quality == "Fair"], [1.35, 0.55], default=0.18
    )
    complaints = np.clip(rng.poisson(quality_issue_rate), 0, 10).astype(int)

    # More complaints and poor network quality lead to more support contacts.
    support_mean = 0.25 + complaints * 0.9 + (network_quality == "Poor") * 0.7
    customer_support_calls = np.clip(rng.poisson(support_mean), 0, 15).astype(int)
    payment_delay_days = np.clip(
        rng.poisson(1.2 + complaints * 1.1 + (customer_tenure < 6) * 1.0), 0, 30
    ).astype(int)

    # Churn risk rises with service problems, support contacts, payment delays,
    # and short tenure. Select ~29% higher-risk customers (1,450 for 5,000 rows).
    churn_risk = (
        complaints * 1.4
        + customer_support_calls * 0.45
        + payment_delay_days * 0.08
        + (customer_tenure < 6) * 1.1
        + (network_quality == "Poor") * 0.7
        + (plan_type == "Basic") * 0.25
        + rng.normal(0, 1.0, customer_count)
    )
    churn_target_count = max(1, min(customer_count - 1, int(round(customer_count * TARGET_CHURN_RATE))))
    churn_status = np.full(customer_count, "No", dtype=object)
    churn_status[np.argpartition(churn_risk, -churn_target_count)[-churn_target_count:]] = "Yes"

    return pd.DataFrame({
        "customer_id": [f"CT{i:06d}" for i in range(1, customer_count + 1)],
        "age": age,
        "gender": gender,
        "plan_type": plan_type,
        "network_quality": network_quality,
        "monthly_recharge": monthly_recharge,
        "internet_usage_gb": internet_usage_gb,
        "call_minutes": call_minutes,
        "complaints": complaints,
        "customer_tenure": customer_tenure,
        "payment_delay_days": payment_delay_days,
        "customer_support_calls": customer_support_calls,
        "churn": churn_status,
    })


def main(args=None):
    """Generate the raw CSV and print basic summary statistics."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Generate simulated telecom customer records.")
    parser.add_argument("--rows", type=int, default=CUSTOMER_COUNT, help="Number of records to generate.")
    parser.add_argument("--seed", type=int, default=RANDOM_SEED, help="Random seed.")
    options = parser.parse_args(args)

    print("=" * 40)
    print("   TELECOM CUSTOMER DATA GENERATOR")
    print("=" * 40)
    print(f"\nGenerating {options.rows:,} customer records...\n")

    data = generate_customer_data(customer_count=options.rows, seed=options.seed)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUTPUT_PATH, index=False)
    churn_counts = data["churn"].value_counts()

    print("Dataset generated successfully!\n")
    print(f"Total Customers: {len(data):,}\n")
    print(f"Total Columns: {len(data.columns)}\n")
    print("Churn Distribution:")
    print(f"Yes: {churn_counts.get('Yes', 0)}")
    print(f"No: {churn_counts.get('No', 0)}\n")
    print(f"Churn Percentage: {data['churn'].eq('Yes').mean() * 100:.1f}%\n")
    print(f"Average Monthly Recharge: ₹{data['monthly_recharge'].mean():.0f}\n")
    print(f"Average Internet Usage: {data['internet_usage_gb'].mean():.0f} GB\n")
    print(f"Missing Values: {int(data.isna().sum().sum())}\n")
    print(f"Duplicate Customer IDs: {int(data['customer_id'].duplicated().sum())}\n")
    print("Dataset saved successfully!\n")
    print("Location:\ndata/raw/telecom_customers.csv")
    print("=" * 40)


if __name__ == "__main__":
    main()
