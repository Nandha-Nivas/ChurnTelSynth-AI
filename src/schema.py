"""Shared telecom customer feature ranges used across project workflows."""

NUMERIC_RANGES = {
    "age": (18, 80),
    "monthly_recharge": (149, 1499),
    "internet_usage_gb": (0, 150),
    "call_minutes": (0, 2000),
    "complaints": (0, 10),
    "customer_tenure": (1, 120),
    "payment_delay_days": (0, 30),
    "customer_support_calls": (0, 15),
}
