"""FastAPI REST Microservice for ChurnTelSynth AI.

Exposes live REST endpoints for:
- Scalable 10k-50k+ synthetic telecom data generation (CTGAN, Hybrid API, Parametric)
- Customer churn risk prediction with AI retention recommendations
- Natural-language AI scenario synthesis (Gemini / OpenAI / Groq / Smart Engine)
- Live public telecom & demographic enrichment APIs
- Dynamic dataset quality evaluation (KS, TVD, Pearson correlation)
- End-to-end connection health diagnostics

Start server:
    python -m uvicorn src.api_server:app --host 127.0.0.1 --port 8000 --reload
Interactive Swagger docs:
    http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.api_integrations import (
    SCENARIO_PRESETS,
    check_all_connections,
    fetch_public_demographic_seeds,
    fetch_world_bank_telecom_metrics,
    generate_ai_retention_advice,
    generate_ai_scenario,
)
from src.churn_prediction import SYNTHETIC_CATEGORY_MAPS, predict_customer_churn
from src.evaluation import evaluate_datasets
from src.schema import NUMERIC_RANGES
from src.synthetic_generator import (
    MAX_ROWS,
    MIN_ROWS,
    SYNTHETIC_COLUMNS,
    VALID_CATEGORIES,
    dataframe_to_csv_bytes,
    generate_synthetic_data,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_cleaned.csv"
SYNTHETIC_DATA_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
CTGAN_MODEL_PATH = PROJECT_ROOT / "models" / "ctgan_model.pkl"
CHURN_MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"
METRICS_PATH = PROJECT_ROOT / "models" / "churn_metrics.json"

app = FastAPI(
    title="ChurnTelSynth AI REST API",
    description=(
        "Scalable Synthetic Telecom Data Generation (10k-50k+ rows via CTGAN & Hybrid APIs), "
        "Random Forest Churn Risk Inference, AI Scenario Synthesis, and Statistical Fidelity Evaluation."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def _get_ctgan_model():
    from ctgan import CTGAN

    if not CTGAN_MODEL_PATH.is_file():
        raise FileNotFoundError(f"CTGAN model missing: {CTGAN_MODEL_PATH}")
    return CTGAN.load(str(CTGAN_MODEL_PATH))


@lru_cache(maxsize=1)
def _get_churn_model():
    if not CHURN_MODEL_PATH.is_file():
        raise FileNotFoundError(f"Churn model missing: {CHURN_MODEL_PATH}")
    return joblib.load(CHURN_MODEL_PATH)


class ScenarioParams(BaseModel):
    scenario_name: str = "Custom Scenario"
    recharge_multiplier: float = Field(1.0, ge=0.5, le=2.0)
    usage_multiplier: float = Field(1.0, ge=0.4, le=2.2)
    complaint_boost: float = Field(0.0, ge=-2.0, le=4.0)
    churn_probability_shift: float = Field(0.0, ge=-0.20, le=0.35)
    postpaid_target_share: float | None = Field(None, ge=0.05, le=0.85)
    poor_network_boost: float = Field(0.0, ge=-0.20, le=0.40)
    rationale: str = ""


class GenerateRequest(BaseModel):
    rows: int = Field(10_000, ge=MIN_ROWS, le=MAX_ROWS)
    mode: Literal["ctgan", "hybrid_api", "parametric_unlimited"] = "hybrid_api"
    use_public_api_seeds: bool = True
    scenario_params: ScenarioParams | None = None
    preview_limit: int = Field(100, ge=1, le=5000)
    response_format: Literal["json", "csv"] = "json"


class PredictRequest(BaseModel):
    age: int = Field(..., ge=18, le=80)
    gender: Literal["Female", "Male", "Other"]
    plan_type: str
    monthly_recharge: int = Field(..., ge=149, le=1499)
    internet_usage_gb: float = Field(..., ge=0.0, le=150.0)
    call_minutes: int = Field(..., ge=0, le=2000)
    complaints: int = Field(..., ge=0, le=10)
    network_quality: str
    customer_tenure: int = Field(..., ge=1, le=120)
    payment_delay_days: int = Field(..., ge=0, le=30)
    customer_support_calls: int = Field(..., ge=0, le=15)
    auto_align_labels: bool = True
    llm_provider: str = "Built-in Smart Engine (No Key Needed)"
    llm_api_key: str = ""


class AIScenarioRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=600)
    provider: str = "Built-in Smart Engine (No Key Needed)"
    api_key: str = ""
    model_name: str | None = None


class EvaluateRequest(BaseModel):
    rows: int | None = Field(None, ge=100, le=MAX_ROWS)
    mode: Literal["ctgan", "hybrid_api", "parametric_unlimited"] = "ctgan"


@app.get("/api/v1/health")
def health_check() -> dict[str, Any]:
    return {
        "status": "online",
        "service": "ChurnTelSynth AI REST API",
        "version": "2.0.0",
        "min_rows": MIN_ROWS,
        "max_rows": MAX_ROWS,
        "modes": ["ctgan", "hybrid_api", "parametric_unlimited"],
        "ctgan_model_present": CTGAN_MODEL_PATH.is_file(),
        "churn_model_present": CHURN_MODEL_PATH.is_file(),
    }


@app.get("/api/v1/schema")
def get_schema() -> dict[str, Any]:
    return {
        "columns": SYNTHETIC_COLUMNS,
        "numeric_ranges": NUMERIC_RANGES,
        "valid_categories": {k: sorted(v) for k, v in VALID_CATEGORIES.items()},
        "scenario_presets": SCENARIO_PRESETS,
    }


@app.get("/api/v1/connections")
def get_connections() -> dict[str, Any]:
    checks = check_all_connections(api_base_url="http://127.0.0.1:8000")
    return {
        "all_ok": all(item["ok"] for item in checks),
        "checks": checks,
    }


@app.get("/api/v1/external/telecom-metrics")
def get_external_telecom_metrics() -> dict[str, Any]:
    return {
        "world_bank": fetch_world_bank_telecom_metrics(),
        "demographic_seeds": fetch_public_demographic_seeds(sample_size=30),
    }


@app.post("/api/v1/ai-scenario")
def create_ai_scenario(req: AIScenarioRequest) -> dict[str, Any]:
    return generate_ai_scenario(
        prompt=req.prompt,
        provider_label=req.provider,
        api_key=req.api_key,
        model_name=req.model_name,
    )


@app.post("/api/v1/generate")
def generate_cohort(req: GenerateRequest):
    try:
        demographic_seed = fetch_public_demographic_seeds(sample_size=40) if req.use_public_api_seeds else None
        scenario_dict = req.scenario_params.model_dump() if req.scenario_params else None
        model = None if req.mode == "parametric_unlimited" else _get_ctgan_model()

        df, seconds = generate_synthetic_data(
            rows=req.rows,
            save_path=None,
            model=model,
            mode=req.mode,
            scenario_params=scenario_dict,
            demographic_seed=demographic_seed,
        )

        if req.response_format == "csv":
            csv_bytes = dataframe_to_csv_bytes(df)
            return Response(
                content=csv_bytes,
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=churntelsynth_{req.rows}_rows.csv"},
            )

        preview_df = df.head(req.preview_limit)
        return {
            "status": "completed",
            "rows_generated": int(len(df)),
            "mode": req.mode,
            "generation_seconds": round(seconds, 3),
            "api_seed_used": bool(demographic_seed and demographic_seed.get("connected")),
            "api_seed_source": demographic_seed.get("source") if demographic_seed else "None",
            "summary": {
                "churn_yes": int(df["churn"].eq("Yes").sum()),
                "churn_no": int(df["churn"].eq("No").sum()),
                "churn_rate_percent": round(float(df["churn"].eq("Yes").mean() * 100), 2),
                "avg_monthly_recharge": round(float(df["monthly_recharge"].mean()), 2),
                "avg_internet_usage_gb": round(float(df["internet_usage_gb"].mean()), 2),
                "avg_complaints": round(float(df["complaints"].mean()), 2),
                "plan_distribution": df["plan_type"].value_counts().to_dict(),
                "network_distribution": df["network_quality"].value_counts().to_dict(),
            },
            "preview_count": len(preview_df),
            "records": preview_df.to_dict(orient="records"),
        }
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/v1/predict")
def predict_churn(req: PredictRequest) -> dict[str, Any]:
    customer = {
        "age": req.age,
        "gender": req.gender,
        "plan_type": req.plan_type,
        "monthly_recharge": req.monthly_recharge,
        "internet_usage_gb": req.internet_usage_gb,
        "call_minutes": req.call_minutes,
        "complaints": req.complaints,
        "network_quality": req.network_quality,
        "customer_tenure": req.customer_tenure,
        "payment_delay_days": req.payment_delay_days,
        "customer_support_calls": req.customer_support_calls,
    }
    if req.auto_align_labels:
        customer["plan_type"] = SYNTHETIC_CATEGORY_MAPS["plan_type"].get(customer["plan_type"], customer["plan_type"])
        customer["network_quality"] = SYNTHETIC_CATEGORY_MAPS["network_quality"].get(
            customer["network_quality"], customer["network_quality"]
        )
    try:
        model = _get_churn_model()
        prediction = predict_customer_churn(customer, model=model)
        advice = generate_ai_retention_advice(
            customer=customer,
            prediction=prediction,
            provider_label=req.llm_provider,
            api_key=req.llm_api_key,
        )
        return {
            "prediction": prediction["prediction"],
            "probability": round(prediction["probability"], 4),
            "risk_tier": (
                "Critical"
                if prediction["probability"] >= 0.70
                else ("Elevated" if prediction["probability"] >= 0.45 else "Low")
            ),
            "retention_advice": advice["advice"],
            "advice_source": advice["source"],
        }
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/v1/evaluate")
def evaluate_live_or_saved(req: EvaluateRequest) -> dict[str, Any]:
    try:
        original = pd.read_csv(ORIGINAL_DATA_PATH)
        with METRICS_PATH.open("r", encoding="utf-8") as metrics_file:
            metrics = json.load(metrics_file)
        if req.rows:
            model = None if req.mode == "parametric_unlimited" else _get_ctgan_model()
            synthetic, seconds = generate_synthetic_data(rows=req.rows, save_path=None, model=model, mode=req.mode)
        else:
            synthetic = pd.read_csv(SYNTHETIC_DATA_PATH)
            seconds = 0.0
        report = evaluate_datasets(original, synthetic, metrics)
        return {
            "evaluated_rows": int(len(synthetic)),
            "generation_seconds": round(seconds, 3),
            "report": report,
        }
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
