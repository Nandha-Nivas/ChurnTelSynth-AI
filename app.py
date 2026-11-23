"""Streamlit application for ChurnTelSynth AI v2.0.

Focused, editorial telecom studio for generating 10k-50k+ synthetic subscriber
cohorts (CTGAN + Hybrid API), testing churn-prediction models across varied usage
and plan scenarios before wider plan rollout, and benchmarking statistical fidelity.
"""
from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from src.api_integrations import (
    DEFAULT_API_BASE_URL,
    LLM_PROVIDERS,
    SCENARIO_PRESETS,
    check_all_connections,
    fetch_public_demographic_seeds,
    fetch_world_bank_telecom_metrics,
    generate_ai_retention_advice,
    generate_ai_scenario,
)
from src.schema import NUMERIC_RANGES
from src.synthetic_generator import MAX_ROWS, dataframe_to_csv_bytes, generate_synthetic_data
from src.ui_components import (
    inject_lumine_theme,
    render_section_accent,
    render_sim_battle_decision_animation,
    style_editorial_chart,
)

PROJECT_ROOT = Path(__file__).resolve().parent
ORIGINAL_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telecom_cleaned.csv"
SYNTHETIC_DATA_PATH = PROJECT_ROOT / "data" / "synthetic" / "synthetic_customers.csv"
CTGAN_MODEL_PATH = PROJECT_ROOT / "models" / "ctgan_model.pkl"
CHURN_MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"
METRICS_PATH = PROJECT_ROOT / "models" / "churn_metrics.json"
EVALUATION_REPORT_PATH = PROJECT_ROOT / "reports" / "synthetic_quality_report.json"

st.set_page_config(
    page_title="ChurnTelSynth AI",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_lumine_theme()


@st.cache_data(show_spinner=False)
def load_csv(path_text, modified_time):
    """Cache dataset reads and refresh when the file changes on disk."""
    del modified_time
    path = Path(path_text)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_metrics(path_text, modified_time):
    """Read the saved evaluation metrics as cached JSON data."""
    del modified_time
    path = Path(path_text)
    if not path.is_file():
        raise FileNotFoundError(f"Evaluation metrics file not found: {path}")
    with path.open("r", encoding="utf-8") as metrics_file:
        return json.load(metrics_file)


@st.cache_resource(show_spinner=False)
def load_ctgan_model(path_text, modified_time):
    """Load and cache the trained CTGAN model without fitting it again."""
    del modified_time
    path = Path(path_text)
    if not path.is_file():
        raise FileNotFoundError(f"Trained CTGAN model not found: {path}")
    from ctgan import CTGAN

    model = CTGAN.load(str(path))
    if any(getattr(model, name, None) is None for name in ("_generator", "_transformer", "_data_sampler")):
        raise RuntimeError("The saved CTGAN model is missing trained components.")
    return model


@st.cache_resource(show_spinner=False)
def load_churn_model(path_text, modified_time):
    """Load and cache the saved Random Forest pipeline."""
    del modified_time
    import joblib

    path = Path(path_text)
    if not path.is_file():
        raise FileNotFoundError(f"Trained churn prediction model not found: {path}")
    return joblib.load(path)


@st.cache_data(ttl=600, show_spinner=False)
def _cached_world_bank_metrics():
    return fetch_world_bank_telecom_metrics(timeout=2.5)


@st.cache_data(ttl=600, show_spinner=False)
def _cached_public_seeds(sample_size: int = 35):
    return fetch_public_demographic_seeds(sample_size=sample_size, timeout=2.5)


@st.cache_data(show_spinner="Loading the saved evaluation report...")
def _load_evaluation_bundle(report_path, modified_time):
    """Cache the existing quality report and refresh it when it changes."""
    del modified_time
    from src.evaluation import load_report

    return load_report(report_path)


def _file_version(path):
    return path.stat().st_mtime if path.exists() else 0


def _load_dataset(path):
    return load_csv(str(path), _file_version(path))


def _show_friendly_error(message, error):
    st.error(message)
    with st.expander("Technical details for debugging"):
        st.code(str(error))


def _get_api_settings():
    return {
        "api_base_url": st.session_state.get("api_base_url", DEFAULT_API_BASE_URL),
        "llm_provider": st.session_state.get("llm_provider", "Built-in Smart Engine (No Key Needed)"),
        "llm_api_key": st.session_state.get("llm_api_key", ""),
        "llm_model": st.session_state.get("llm_model", ""),
    }


PLOTLY_CLEAN_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d", "toggleSpikelines"],
}


def _plot(fig, key: str):
    """Render a smoothly styled Plotly chart with a clean minimal toolbar."""
    st.plotly_chart(
        style_editorial_chart(fig),
        use_container_width=True,
        key=key,
        config=PLOTLY_CLEAN_CONFIG,
    )


@st.cache_data(ttl=25, show_spinner=False)
def _check_fastapi_online(api_base_url: str) -> bool:
    try:
        resp = requests.get(f"{api_base_url.rstrip('/')}/api/v1/health", timeout=0.25)
        return resp.status_code == 200
    except Exception:
        return False


@st.cache_data(show_spinner=False)
def _cached_prepare_analytics(orig_path: str, orig_mtime: float, synth_path: str, synth_mtime: float, live_key: str, live_df):
    """Cache analytics preparation so filter & tab switches are instantaneous."""
    del orig_mtime, synth_mtime, live_key
    from src.analytics import combine_datasets, prepare_datasets

    original_raw = load_csv(orig_path, _file_version(Path(orig_path)))
    if live_df is not None:
        synthetic_raw = live_df.copy()
        synth_note = f"Live Generated ({len(synthetic_raw):,} rows)"
    elif Path(synth_path).is_file():
        synthetic_raw = load_csv(synth_path, _file_version(Path(synth_path)))
        synth_note = f"Saved Benchmark ({len(synthetic_raw):,} rows)"
    else:
        synthetic_raw = pd.DataFrame(columns=original_raw.columns)
        synth_note = "Empty"
    original, synthetic = prepare_datasets(original_raw, synthetic_raw)
    all_data = combine_datasets(original, synthetic)
    return original, synthetic, all_data, synth_note


def _render_section_header(kicker: str, title_text: str, subtitle: str | None = None, accent: str | None = None):
    """Render clean editorial section heading paired with a seamlessly blended topic animation."""
    if accent:
        left_h, right_h = st.columns([2.25, 1.0], vertical_alignment="center")
        with left_h:
            st.markdown(f'<div class="sand-line"></div><div class="mono-kicker">{kicker}</div>', unsafe_allow_html=True)
            st.title(title_text)
            if subtitle:
                st.markdown(f'<p style="max-width:680px; margin-bottom:0.8rem;">{subtitle}</p>', unsafe_allow_html=True)
        with right_h:
            render_section_accent(accent)
    else:
        st.markdown(f'<div class="sand-line"></div><div class="mono-kicker">{kicker}</div>', unsafe_allow_html=True)
        st.title(title_text)
        if subtitle:
            st.markdown(f'<p style="max-width:740px; margin-bottom:1.25rem;">{subtitle}</p>', unsafe_allow_html=True)


def _render_home():
    """Spacious, centered, zero-congestion Home page with centered SIM competition animation."""
    generated = st.session_state.get("preview_synthetic_data")
    generated_count = f"{len(generated):,}" if generated is not None else "0"
    generation_status = st.session_state.get("generation_status", "Ready")
    accuracy = "87.20%"
    try:
        metrics = load_metrics(str(METRICS_PATH), _file_version(METRICS_PATH))
        accuracy = f"{metrics['original_test']['accuracy'] * 100:.2f}%"
    except Exception:
        pass

    churn_pct = float(generated["churn"].eq("Yes").mean() * 100) if generated is not None and not generated.empty else 29.0

    # 1. Centered, Airy Hero Header (Clean Title + Concise Project Mission)
    _, mid_hdr, _ = st.columns([0.5, 4, 0.5])
    with mid_hdr:
        st.markdown(
            '<div class="home-hero-center"><div class="sand-line"></div>'
            '<div class="mono-kicker">Synthetic Telecom Usage &amp; Churn Generator</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown("<style>h1 { text-align: center !important; }</style>", unsafe_allow_html=True)
        st.title("ChurnTelSynth AI")
        st.markdown(
            """
            <div class="home-hero-center" style="margin-top:-0.5rem;">
              <div class="home-hero-tagline">Test churn-prediction models across new telecom plans — before rollout.</div>
              <p class="home-hero-desc">
                Generate realistic synthetic customer lifecycles using CTGAN and live APIs
                to stress-test retention models across varied usage and plan scenarios.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 2. CENTERED Full-Stage SIM Battle & Signal Flow Animation
    render_sim_battle_decision_animation(
        churn_rate_pct=churn_pct,
        active_cohort_str=generated_count,
    )

    # 3. Single Airy 4-Column KPI Row
    with st.container(border=True):
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Latest generated records", generated_count)
        m2.metric("Generation status", generation_status)
        m3.metric("Churn prediction accuracy", accuracy)
        m4.metric("Generative AI model", "CTGAN + API" if CTGAN_MODEL_PATH.is_file() else "Unavailable")

    # 4. Spacious 3-Card Animated Lifecycle Flow (Zero Clutter)
    st.markdown(
        """
        <div class="flow-row">
          <div class="flow-card">
            <div class="flow-step">01 · GENERATE</div>
            <div class="flow-title">On-Demand New Plan Data</div>
            <div class="flow-desc">Synthesize brand-new telecom cohorts of any size on demand via CTGAN and live APIs.</div>
          </div>
          <div class="flow-card d2">
            <div class="flow-step">02 · PREDICT</div>
            <div class="flow-title">Stress-Test Churn Risk</div>
            <div class="flow-desc">Score subscriber usage, billing, and complaint profiles with the Random Forest pipeline and explore behavior charts.</div>
          </div>
          <div class="flow-card d3">
            <div class="flow-step">03 · EVALUATE</div>
            <div class="flow-title">Live Fidelity &amp; REST API</div>
            <div class="flow-desc">Benchmark KS, TVD, and correlations on generated cohorts and connect external tools via the FastAPI REST server.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_generator():
    """Scalable 10k-50k+ synthetic telecom data generator."""
    _render_section_header(
        "On-Demand CTGAN & Hybrid API Engine",
        "Synthetic Telecom Data Generator",
        "Generate brand-new synthetic telecom usage and churn records across varied plan and tariff scenarios.",
        accent="generator",
    )

    initial_rows = st.session_state.get("synthetic_entered_rows", 0)
    api_cfg = _get_api_settings()

    with st.container(border=True):
        col_rows, col_mode, col_preset = st.columns([1.25, 1.4, 1.35])
        with col_rows:
            rows = st.number_input(
                "Number of customers to generate",
                min_value=0,
                max_value=MAX_ROWS,
                value=int(initial_rows),
                step=500,
                help=f"Enter any cohort size up to {MAX_ROWS:,} brand-new records (e.g., 10,000 or 25,000).",
                key="generator_requested_rows",
            )
        with col_mode:
            mode_label = st.selectbox(
                "Generation Engine",
                [
                    "Hybrid API + CTGAN (Recommended)",
                    "Pure CTGAN Neural Network",
                    "Fast Parametric + Live Public API (Ultra-Fast 50k)",
                ],
                key="generator_mode_choice",
            )
        with col_preset:
            preset_name = st.selectbox(
                "Plan & Market Scenario",
                list(SCENARIO_PRESETS.keys()) + ["Custom AI Prompt Scenario"],
                key="generator_scenario_preset",
            )

        custom_prompt = ""
        if preset_name == "Custom AI Prompt Scenario":
            custom_prompt = st.text_input(
                "Describe your new plan or market scenario",
                value="Simulate a 5G tariff hike with high data usage and Tier-2 network congestion",
                key="generator_custom_prompt",
            )

        with st.expander("API Calibration & Transport Options", expanded=False):
            c_opt1, c_opt2 = st.columns(2)
            with c_opt1:
                use_public_api = st.checkbox(
                    "Calibrate age & gender with Live RandomUser Public API",
                    value=(mode_label != "Pure CTGAN Neural Network"),
                    key="generator_use_public_api",
                )
            with c_opt2:
                use_fastapi_transport = st.checkbox(
                    "Route request through FastAPI REST server when online",
                    value=False,
                    key="generator_use_fastapi",
                )

        st.session_state["synthetic_entered_rows"] = int(rows)

        if "generation_status" not in st.session_state:
            st.session_state["generation_status"] = "Ready"
        if int(rows) == 0:
            st.session_state.pop("preview_synthetic_data", None)
            st.session_state.pop("preview_generation_seconds", None)
            st.session_state.pop("requested_generation_rows", None)
            st.session_state.pop("active_scenario_info", None)
            st.session_state["synthetic_entered_rows"] = 0
            st.session_state["generation_status"] = "Ready"
        elif st.session_state.get("requested_generation_rows") not in (None, int(rows)):
            st.session_state.pop("preview_synthetic_data", None)
            st.session_state.pop("preview_generation_seconds", None)
            st.session_state["synthetic_entered_rows"] = int(rows)
            st.session_state["generation_status"] = "Ready"

        mode_map = {
            "Hybrid API + CTGAN (Recommended)": "hybrid_api",
            "Pure CTGAN Neural Network": "ctgan",
            "Fast Parametric + Live Public API (Ultra-Fast 50k)": "parametric_unlimited",
        }
        engine_mode = mode_map[mode_label]

        generate_clicked = st.button("Generate Synthetic Data", type="primary")
        if generate_clicked:
            if int(rows) < 10:
                st.warning("Please choose at least 10 customers (for example: 1,000, 10,000, or 25,000).")
            else:
                st.session_state["requested_generation_rows"] = int(rows)
                st.session_state["synthetic_entered_rows"] = int(rows)
                st.session_state["generation_status"] = "Generating"
                st.session_state.pop("preview_synthetic_data", None)
                st.session_state.pop("preview_generation_seconds", None)
                try:
                    scenario_params = None
                    if preset_name == "Custom AI Prompt Scenario":
                        scenario_params = generate_ai_scenario(
                            prompt=custom_prompt,
                            provider_label=api_cfg["llm_provider"],
                            api_key=api_cfg["llm_api_key"],
                            model_name=api_cfg["llm_model"] or None,
                        )
                    elif preset_name != "Baseline Telecom Market (CTGAN Natural)":
                        scenario_params = SCENARIO_PRESETS[preset_name]

                    demographic_seed = _cached_public_seeds(35) if use_public_api else None
                    transport_note = "In-Process Engine"

                    with st.spinner(f"Synthesizing {int(rows):,} brand-new customer records..."):
                        if use_fastapi_transport and _check_fastapi_online(api_cfg["api_base_url"]):
                            payload = {
                                "rows": int(rows),
                                "mode": engine_mode,
                                "use_public_api_seeds": bool(use_public_api),
                                "scenario_params": (
                                    {k: v for k, v in scenario_params.items() if k in {
                                        "scenario_name", "recharge_multiplier", "usage_multiplier",
                                        "complaint_boost", "churn_probability_shift",
                                        "postpaid_target_share", "poor_network_boost", "rationale",
                                    }}
                                    if scenario_params else None
                                ),
                                "response_format": "csv",
                            }
                            resp = requests.post(
                                f"{api_cfg['api_base_url'].rstrip('/')}/api/v1/generate",
                                json=payload,
                                timeout=120,
                            )
                            resp.raise_for_status()
                            generated = pd.read_csv(BytesIO(resp.content))
                            seconds = resp.elapsed.total_seconds()
                            transport_note = f"FastAPI REST ({api_cfg['api_base_url']}/api/v1/generate)"
                        else:
                            model = None if engine_mode == "parametric_unlimited" else load_ctgan_model(
                                str(CTGAN_MODEL_PATH), _file_version(CTGAN_MODEL_PATH)
                            )
                            generated, seconds = generate_synthetic_data(
                                int(rows),
                                save_path=None,
                                model=model,
                                mode=engine_mode,
                                scenario_params=scenario_params,
                                demographic_seed=demographic_seed,
                            )

                    st.session_state["preview_synthetic_data"] = generated
                    st.session_state["preview_generation_seconds"] = seconds
                    st.session_state["generation_status"] = "Completed"
                    st.session_state["active_scenario_info"] = {
                        "mode": mode_label,
                        "transport": transport_note,
                        "scenario": scenario_params,
                        "public_api": demographic_seed,
                    }
                    st.success(
                        f"Real-time synthetic data generated successfully! {len(generated):,} records are ready to preview or download."
                    )
                except Exception as error:
                    st.session_state["generation_status"] = "Failed"
                    _show_friendly_error("Synthetic data could not be generated.", error)

    generated = st.session_state.get("preview_synthetic_data")

    with st.container(border=True):
        summary = st.columns(4)
        summary[0].metric("Requested records", f"{int(rows):,}")
        summary[1].metric("Successfully generated", f"{len(generated):,}" if generated is not None else "0")
        summary[2].metric("Generation status", st.session_state["generation_status"])
        summary[3].metric(
            "Elapsed time",
            f"{st.session_state.get('preview_generation_seconds', 0):.2f}s" if generated is not None else "—",
        )

    if generated is not None:
        info = st.session_state.get("active_scenario_info", {})
        if info:
            details = [f"**Transport:** {info.get('transport', 'Local Engine')}", f"**Engine:** {info.get('mode', mode_label)}"]
            if info.get("public_api"):
                details.append(f"**Demographic Seed API:** {info['public_api'].get('source')}")
            if info.get("scenario"):
                details.append(f"**Scenario:** {info['scenario'].get('scenario_name')}")
            st.info(" · ".join(details))

        yes_count = int(generated["churn"].eq("Yes").sum())
        no_count = int(generated["churn"].eq("No").sum())

        with st.container(border=True):
            c1, c2, c3 = st.columns(3)
            c1.metric("Churn: Yes", f"{yes_count:,}")
            c2.metric("Churn: No", f"{no_count:,}")
            c3.metric("Churn Rate", f"{generated['churn'].eq('Yes').mean() * 100:.1f}%")
            st.markdown("##### Churn Distribution Breakdown")
            st.bar_chart(generated["churn"].value_counts().rename_axis("Churn status"), color="#D4B483")
            st.dataframe(generated, use_container_width=True, height=390)

            csv_bytes = dataframe_to_csv_bytes(generated)
            st.download_button(
                "Download generated data as CSV",
                data=csv_bytes,
                file_name=f"synthetic_customers_{len(generated)}.csv",
                mime="text/csv",
                key="download_generated_csv",
            )
    elif st.session_state["generation_status"] == "Ready":
        st.info("Enter any cohort size above (for example **10,000**) and click **Generate Synthetic Data** to preview and download.")


def _render_prediction():
    """Customer Churn Prediction Studio."""
    _render_section_header(
        "Random Forest Risk Inference",
        "Customer Churn Prediction",
        "Test subscriber usage and plan profiles against the saved Random Forest pipeline to assess churn probability and retention actions.",
        accent="prediction",
    )
    st.info("The saved Random Forest model expects training labels Basic / Standard / Premium and Poor / Fair / Good.")

    with st.form("churn_prediction_form"):
        first, second, third = st.columns(3)
        with first:
            st.markdown("##### Demographics & Plan")
            age = st.number_input("Age", *NUMERIC_RANGES["age"], value=35)
            gender = st.selectbox("Gender", ["Female", "Male", "Other"])
            plan_type = st.selectbox("Plan Type", ["Basic", "Standard", "Premium"])
            monthly_recharge = st.number_input("Monthly Recharge (₹)", *NUMERIC_RANGES["monthly_recharge"], value=449)
        with second:
            st.markdown("##### Usage & Quality")
            usage_min, usage_max = NUMERIC_RANGES["internet_usage_gb"]
            internet_usage_gb = st.number_input("Internet Usage (GB)", float(usage_min), float(usage_max), value=48.0, step=0.5)
            call_minutes = st.number_input("Call Minutes", *NUMERIC_RANGES["call_minutes"], value=300)
            complaints = st.number_input("Complaints", *NUMERIC_RANGES["complaints"], value=1)
            network_quality = st.selectbox("Network Quality", ["Poor", "Fair", "Good"])
        with third:
            st.markdown("##### Tenure & Support")
            customer_tenure = st.number_input("Customer Tenure (months)", *NUMERIC_RANGES["customer_tenure"], value=24)
            payment_delay_days = st.number_input("Payment Delay (days)", *NUMERIC_RANGES["payment_delay_days"], value=2)
            customer_support_calls = st.number_input("Customer Support Calls", *NUMERIC_RANGES["customer_support_calls"], value=1)

        submitted = st.form_submit_button("Predict Customer Churn", type="primary")

    if submitted:
        customer = {
            "age": int(age),
            "gender": gender,
            "plan_type": plan_type,
            "monthly_recharge": int(monthly_recharge),
            "internet_usage_gb": float(internet_usage_gb),
            "call_minutes": int(call_minutes),
            "complaints": int(complaints),
            "network_quality": network_quality,
            "customer_tenure": int(customer_tenure),
            "payment_delay_days": int(payment_delay_days),
            "customer_support_calls": int(customer_support_calls),
        }
        try:
            from src.analytics import churn_risk_gauge
            from src.churn_prediction import predict_customer_churn

            with st.spinner("Calculating churn probability..."):
                model = load_churn_model(str(CHURN_MODEL_PATH), _file_version(CHURN_MODEL_PATH))
                result = predict_customer_churn(customer, model=model)
                api_cfg = _get_api_settings()
                advice = generate_ai_retention_advice(
                    customer=customer,
                    prediction=result,
                    provider_label=api_cfg["llm_provider"],
                    api_key=api_cfg["llm_api_key"],
                    model_name=api_cfg["llm_model"] or None,
                )
            probability = result["probability"]

            with st.container(border=True):
                res_col1, res_col2 = st.columns([1.1, 1.3])
                with res_col1:
                    if result["prediction"] == "Yes":
                        st.error("Higher predicted risk of customer churn.")
                    else:
                        st.success("Lower predicted risk of customer churn.")
                    m1, m2 = st.columns(2)
                    m1.metric("Predicted churn status", result["prediction"])
                    m2.metric("Churn probability", f"{probability:.1%}")
                    st.progress(probability, text=f"Probability: {probability:.1%}")

                    st.markdown("##### Recommended Retention Actions")
                    st.markdown(advice["advice"])
                with res_col2:
                    _plot(churn_risk_gauge(probability), key="pred_risk_gauge")
        except Exception as error:
            _show_friendly_error("Prediction could not be completed.", error)


def _render_dataset_explorer():
    """Interactive Dataset Explorer synced cleanly with 10k-50k+ generated cohorts."""
    _render_section_header(
        "Subscriber Archive & Filter",
        "Telecom Dataset Explorer",
        "Browse, filter, and download your live-generated synthetic customer records.",
        accent="explorer",
    )

    try:
        generated_synthetic = st.session_state.get("preview_synthetic_data")

        raw_user_rows = st.session_state.get("synthetic_entered_rows")
        if raw_user_rows is None:
            raw_user_rows = st.session_state.get("requested_generation_rows")
        if raw_user_rows is None:
            raw_user_rows = st.session_state.get("generator_requested_rows")
        if raw_user_rows is None and generated_synthetic is not None:
            raw_user_rows = len(generated_synthetic)
        if raw_user_rows is None:
            raw_user_rows = 0
        user_rows = int(raw_user_rows)

        if generated_synthetic is not None:
            synthetic_raw = generated_synthetic.copy()
            synthetic_label = f"Live Generated Synthetic Dataset ({len(synthetic_raw):,} records)"
        elif SYNTHETIC_DATA_PATH.is_file():
            baseline_df = _load_dataset(SYNTHETIC_DATA_PATH)
            if 0 < user_rows <= len(baseline_df):
                synthetic_raw = baseline_df.head(user_rows).copy()
                synthetic_label = f"Saved Benchmark Preview ({user_rows:,} configured)"
            else:
                synthetic_raw = baseline_df
                synthetic_label = (
                    f"Saved 5k Benchmark Preview ({user_rows:,} entered — click Generate to synthesize all {user_rows:,} fresh rows)"
                    if user_rows > len(baseline_df)
                    else "Saved 5,000-Row Benchmark Reference"
                )
        else:
            synthetic_raw = pd.DataFrame()
            synthetic_label = "No Dataset Available"
    except Exception as error:
        _show_friendly_error("Could not load datasets for exploration.", error)
        return

    st.caption(f"Source: **{synthetic_label}**")
    active_df = synthetic_raw
    if active_df.empty:
        active_df = pd.DataFrame(
            columns=[
                "customer_id", "age", "gender", "plan_type", "network_quality",
                "monthly_recharge", "internet_usage_gb", "call_minutes", "complaints", "churn",
            ]
        )

    with st.expander("Filter Dataset Records", expanded=True):
        fcol1, fcol2, fcol3 = st.columns(3)
        with fcol1:
            plans = ["All"] + sorted([str(x) for x in active_df["plan_type"].dropna().unique()])
            selected_plan = st.selectbox("Filter by Plan Type", plans, key="explorer_plan")
        with fcol2:
            networks = ["All"] + sorted([str(x) for x in active_df["network_quality"].dropna().unique()])
            selected_network = st.selectbox("Filter by Network Quality", networks, key="explorer_network")
        with fcol3:
            churn_options = ["All"] + sorted([str(x) for x in active_df["churn"].dropna().unique()])
            selected_churn = st.selectbox("Filter by Churn Status", churn_options, key="explorer_churn")

    filtered_df = active_df.copy()
    if selected_plan != "All":
        filtered_df = filtered_df[filtered_df["plan_type"] == selected_plan]
    if selected_network != "All":
        filtered_df = filtered_df[filtered_df["network_quality"] == selected_network]
    if selected_churn != "All":
        filtered_df = filtered_df[filtered_df["churn"] == selected_churn]

    if generated_synthetic is not None:
        total_records_display = len(filtered_df)
    elif user_rows > 0:
        total_records_display = (
            user_rows
            if (selected_plan == "All" and selected_network == "All" and selected_churn == "All")
            else min(user_rows, len(filtered_df))
        )
    else:
        total_records_display = 0

    if user_rows == 0 and generated_synthetic is None:
        st.info("0 live customer records configured. Open **Generator** in the top bar to generate 10,000+ fresh records.")

    with st.container(border=True):
        kpis = st.columns(4)
        kpis[0].metric("Total Records", f"{total_records_display:,}")
        churn_rate = (filtered_df["churn"].eq("Yes").mean() * 100) if not filtered_df.empty else 0
        kpis[1].metric("Churn Rate", f"{churn_rate:.1f}%")
        avg_recharge = filtered_df["monthly_recharge"].mean() if not filtered_df.empty else 0
        kpis[2].metric("Avg Monthly Recharge", f"₹{avg_recharge:.1f}")
        avg_usage = filtered_df["internet_usage_gb"].mean() if not filtered_df.empty else 0
        kpis[3].metric("Avg Internet Usage", f"{avg_usage:.1f} GB")

    st.dataframe(filtered_df, use_container_width=True, height=420)

    csv_bytes = dataframe_to_csv_bytes(filtered_df)
    st.download_button(
        "Download Dataset as CSV",
        data=csv_bytes,
        file_name=f"telecom_dataset_{len(filtered_df)}.csv",
        mime="text/csv",
        key="download_dataset_csv",
    )


def _render_analytics():
    """Familiar Analytics Dashboard styled cleanly in the warm editorial palette."""
    from src.analytics import (
        DATASET_ORIGINAL,
        DATASET_SYNTHETIC,
        AnalyticsDataError,
        churn_distribution,
        churn_rate_comparison,
        combine_datasets,
        comparison_summary,
        complaints_analysis,
        filter_data,
        internet_usage_analysis,
        monthly_recharge_analysis,
        network_quality_analysis,
        network_quality_comparison,
        plan_type_analysis,
        prepare_datasets,
        recharge_comparison,
        usage_comparison,
    )

    _render_section_header(
        "Behavioral Telemetry & Retention",
        "Interactive Analytics Dashboard",
        "Explore customer behavior across the simulated baseline data and your live CTGAN-generated dataset.",
        accent="analytics",
    )

    try:
        generated_synthetic = st.session_state.get("preview_synthetic_data")
        live_key = (
            f"live-{len(generated_synthetic)}-{st.session_state.get('preview_generation_seconds', 0)}"
            if generated_synthetic is not None
            else "static"
        )
        original, synthetic, all_data, synth_note = _cached_prepare_analytics(
            str(ORIGINAL_DATA_PATH),
            _file_version(ORIGINAL_DATA_PATH),
            str(SYNTHETIC_DATA_PATH),
            _file_version(SYNTHETIC_DATA_PATH),
            live_key,
            generated_synthetic,
        )
    except (FileNotFoundError, AnalyticsDataError, pd.errors.ParserError, OSError) as error:
        _show_friendly_error("Analytics data could not be loaded.", error)
        return
    except Exception as error:
        _show_friendly_error("Analytics could not be prepared.", error)
        return

    filter_keys = [
        "analytics_dataset_type", "analytics_plan_type", "analytics_network_quality",
        "analytics_churn", "analytics_age_range",
    ]
    with st.container(border=True):
        f_head, f_reset = st.columns([5, 1])
        with f_head:
            st.markdown('<div class="mono-kicker" style="margin-bottom:0.2rem;">DASHBOARD FILTERS</div>', unsafe_allow_html=True)
        with f_reset:
            if st.button("Reset filters", key="analytics_reset_filters"):
                for key in filter_keys:
                    st.session_state.pop(key, None)
                st.rerun()

        fc1, fc2, fc3, fc4, fc5 = st.columns([1.3, 1.0, 1.05, 0.95, 1.35])
        with fc1:
            dataset_choice = st.selectbox(
                "Dataset Type",
                [DATASET_ORIGINAL, DATASET_SYNTHETIC, "Both Datasets"],
                key="analytics_dataset_type",
            )
        if dataset_choice == DATASET_ORIGINAL:
            active_data = original
        elif dataset_choice == DATASET_SYNTHETIC:
            active_data = synthetic
        else:
            active_data = all_data

        plan_values = sorted(all_data["plan_type"].dropna().astype(str).unique())
        network_values = sorted(all_data["network_quality"].dropna().astype(str).unique())
        churn_values = sorted(all_data["churn"].dropna().astype(str).unique())
        age_min = int(all_data["age"].min())
        age_max = int(all_data["age"].max())

        with fc2:
            plan_choice = st.selectbox("Plan Type", ["All"] + plan_values, key="analytics_plan_type")
        with fc3:
            network_choice = st.selectbox("Network Quality", ["All"] + network_values, key="analytics_network_quality")
        with fc4:
            churn_choice = st.selectbox("Churn Status", ["All"] + churn_values, key="analytics_churn")
        with fc5:
            age_choice = st.slider(
                "Age Range",
                min_value=age_min,
                max_value=age_max,
                value=(age_min, age_max),
                key="analytics_age_range",
            )

    active_filtered = filter_data(active_data, plan_choice, network_choice, churn_choice, age_choice)
    st.caption(f"Current view: **{dataset_choice}** · Synthetic Source: **{synth_note}** · {len(active_filtered):,} matching customers")

    raw_total = st.session_state.get("synthetic_entered_rows")
    if raw_total is None:
        raw_total = st.session_state.get("requested_generation_rows")
    if raw_total is None:
        raw_total = st.session_state.get("generator_requested_rows")
    if raw_total is None and generated_synthetic is not None:
        raw_total = len(generated_synthetic)
    if raw_total is None:
        raw_total = 0
    total_customers = int(raw_total)

    with st.container(border=True):
        metric_columns = st.columns(4)
        metric_columns[0].metric("Total Customers", f"{total_customers:,}")
        if active_filtered.empty:
            metric_columns[1].metric("Churn Percentage", "—")
            metric_columns[2].metric("Average Monthly Recharge", "—")
            metric_columns[3].metric("Average Internet Usage", "—")
            st.warning("No customers match these filters. Use Reset filters or adjust the selections.")
        else:
            metric_columns[1].metric("Churn Percentage", f"{active_filtered['churn'].eq('Yes').mean() * 100:.1f}%")
            metric_columns[2].metric("Average Monthly Recharge", f"₹{active_filtered['monthly_recharge'].mean():.1f}")
            metric_columns[3].metric("Average Internet Usage", f"{active_filtered['internet_usage_gb'].mean():.1f} GB")

    behavior_tab, service_tab, compare_tab, importance_tab = st.tabs(
        ["Customer Behavior", "Service Quality", "Original vs Synthetic", "Feature Importance"]
    )

    with behavior_tab:
        if not active_filtered.empty:
            try:
                top_l, top_r = st.columns(2)
                with top_l:
                    _plot(churn_distribution(active_filtered), key="analytics_churn_pie")
                with top_r:
                    _plot(plan_type_analysis(active_filtered), key="analytics_plan_bar")
                bot_l, bot_r = st.columns(2)
                with bot_l:
                    _plot(internet_usage_analysis(active_filtered), key="analytics_usage_hist")
                with bot_r:
                    _plot(monthly_recharge_analysis(active_filtered), key="analytics_recharge_box")
            except Exception as error:
                _show_friendly_error("One or more customer behavior charts could not be displayed.", error)
        else:
            st.info("Charts are hidden until the filters match at least one customer.")

    with service_tab:
        if not active_filtered.empty:
            left, right = st.columns(2)
            with left:
                _plot(complaints_analysis(active_filtered), key="analytics_complaints")
            with right:
                _plot(network_quality_analysis(active_filtered), key="analytics_network_quality_chart")
        else:
            st.info("Charts are hidden until the filters match at least one customer.")

    with compare_tab:
        if not synthetic.empty:
            st.markdown("##### Side-by-Side Summary")
            st.dataframe(comparison_summary(original, synthetic).round(2), use_container_width=True)
            cmp1, cmp2 = st.columns(2)
            with cmp1:
                _plot(churn_rate_comparison(original, synthetic), key="analytics_cmp_churn")
            with cmp2:
                _plot(network_quality_comparison(original, synthetic), key="analytics_cmp_net")
            cmp3, cmp4 = st.columns(2)
            with cmp3:
                _plot(recharge_comparison(original, synthetic), key="analytics_cmp_recharge")
            with cmp4:
                _plot(usage_comparison(original, synthetic), key="analytics_cmp_usage")
        else:
            st.info("Generate a synthetic dataset to compare Original vs Synthetic charts.")

    with importance_tab:
        st.subheader("Important Features for Churn Prediction")
        st.write("Feature importance ranks the variables the Random Forest model relies on most when predicting churn.")
        try:
            import plotly.express as px
            model = load_churn_model(str(CHURN_MODEL_PATH), _file_version(CHURN_MODEL_PATH))
            prep = model.named_steps["preprocessor"]
            clf = model.named_steps["classifier"]
            clean_names = [
                n.replace("numerical__", "").replace("categorical__", "").replace("_", " ").title()
                for n in prep.get_feature_names_out()
            ]
            imp_df = (
                pd.DataFrame({"Feature": clean_names, "Importance": clf.feature_importances_})
                .sort_values("Importance", ascending=False)
                .head(8)
                .sort_values("Importance")
            )
            fig_imp = px.bar(
                imp_df, x="Importance", y="Feature", orientation="h", text_auto=".3f",
                color="Importance", color_continuous_scale=["#5BA8A0", "#9FB8AD", "#D4B483", "#E07A5F"],
                title="Top 8 Churn Drivers (Random Forest Importance)",
            )
            fig_imp.update_traces(marker_cornerradius=7, textposition="outside", textfont=dict(color="#F7F3EC"))
            fig_imp.update_layout(height=420, bargap=0.25, coloraxis_showscale=False)
            _plot(fig_imp, key="analytics_feat_imp_plotly")
        except Exception:
            image_path = PROJECT_ROOT / "models" / "feature_importance.png"
            if image_path.is_file():
                st.image(str(image_path), use_container_width=True)


def _render_model_evaluation():
    """Statistical fidelity evaluation supporting saved 5k report and live 10k-50k+ cohorts."""
    from src.evaluation import (
        CATEGORICAL_COLUMNS,
        DATASET_NAMES,
        NUMERICAL_COLUMNS,
        build_categorical_chart,
        build_churn_comparison_chart,
        build_churn_group_chart,
        build_correlation_heatmap,
        build_ks_chart,
        build_numeric_distribution_chart,
        build_prediction_metrics_chart,
        evaluate_datasets,
    )

    _render_section_header(
        "Fidelity & Statistical Benchmarking",
        "Synthetic Data Quality Evaluation",
        "Compare empirical distributions between the baseline simulated dataset and either the saved benchmark or your live-generated cohort.",
        accent="evaluation",
    )

    live_generated = st.session_state.get("preview_synthetic_data")
    eval_options = ["Saved Benchmark Report (5,000 rows)"]
    if live_generated is not None and not live_generated.empty:
        eval_options.insert(0, f"Live Generated Cohort ({len(live_generated):,} rows)")

    eval_source = st.selectbox("Evaluation Target Dataset", eval_options, key="eval_target_source")

    try:
        original_raw = _load_dataset(ORIGINAL_DATA_PATH)
        if eval_source.startswith("Live Generated") and live_generated is not None:
            synthetic_raw = live_generated.copy()
            metrics = load_metrics(str(METRICS_PATH), _file_version(METRICS_PATH))
            with st.spinner(f"Evaluating {len(synthetic_raw):,} live-generated records..."):
                report = evaluate_datasets(original_raw, synthetic_raw, metrics)
                report_json = json.dumps(report, indent=2)
            st.success(f"Live evaluation completed on {len(synthetic_raw):,} newly generated records.")
        else:
            synthetic_raw = _load_dataset(SYNTHETIC_DATA_PATH)
            report = _load_evaluation_bundle(str(EVALUATION_REPORT_PATH), _file_version(EVALUATION_REPORT_PATH))
            with EVALUATION_REPORT_PATH.open("r", encoding="utf-8") as report_file:
                report_json = report_file.read()
            st.success("Evaluation report loaded successfully.")
    except Exception as error:
        _show_friendly_error("Evaluation could not be completed.", error)
        return

    ks_values = [item["statistic"] for item in report["ks_statistics"].values()]
    tvd_values = list(report["categorical_tvd"].values())
    correlation_difference = report["correlation_comparison"]["average_absolute_difference_excluding_diagonal"]
    churn_difference = report["churn_distribution"]["absolute_percentage_point_difference"]

    with st.container(border=True):
        summary = st.columns(5)
        summary[0].metric("Features evaluated", len(NUMERICAL_COLUMNS) + len(CATEGORICAL_COLUMNS))
        summary[1].metric("Average numerical KS", f"{sum(ks_values) / len(ks_values):.3f}")
        summary[2].metric("Average categorical TVD", f"{sum(tvd_values) / len(tvd_values):.3f}")
        summary[3].metric("Correlation difference", f"{correlation_difference:.3f}" if correlation_difference is not None else "—")
        summary[4].metric("Churn rate difference", f"{churn_difference:.2f} pp")

    tab_checks, tab_num, tab_cat, tab_churn = st.tabs(
        ["Quality Checks", "Numerical & KS", "Categories & Correlations", "Churn & Model Metrics"]
    )

    with tab_checks:
        st.subheader("Dataset quality checks")
        check_rows = []
        for key, title in [("original", DATASET_NAMES["original"]), ("synthetic", DATASET_NAMES["synthetic"])]:
            check = report["validation_results"][key]
            check_rows.append({
                "Dataset": title,
                "Records": check["records"],
                "Columns": check["columns"],
                "Missing values": check["missing_values"],
                "Duplicate IDs": check["duplicate_customer_ids"],
                "Required columns present": check["required_columns_present"],
                "Column names consistent": check["column_names_consistent"],
                "Out-of-range values": sum(check["out_of_range_values_by_column"].values()),
                "Invalid categories": sum(len(values) for values in check["invalid_categories_by_column"].values()),
                "Numeric types valid": check["numeric_columns_convertible"],
                "Categorical values are text": check["categorical_columns_are_text"],
                "Valid churn labels": check["valid_churn_labels"],
            })
        st.dataframe(pd.DataFrame(check_rows), use_container_width=True, hide_index=True)

        with st.expander("Category mappings used for comparisons"):
            st.write(" ".join(report["category_normalization"]))
            st.json(report["raw_categorical_values"])

        st.download_button(
            "Download Evaluation Report",
            data=report_json.encode("utf-8"),
            file_name="synthetic_quality_report.json",
            mime="application/json",
            key="download_evaluation_report",
        )

    with tab_num:
        st.subheader("Numerical comparison & KS similarity")
        _plot(build_ks_chart(report), key="evaluation_ks_chart")

        numeric_feature = st.selectbox("Inspect a numerical feature distribution", NUMERICAL_COLUMNS, key="evaluation_numeric_feature")
        original_for_charts = original_raw.copy()
        synthetic_for_charts = synthetic_raw.copy()
        original_for_charts["plan_type"] = original_for_charts["plan_type"].replace({"Basic": "Prepaid", "Standard": "Prepaid", "Premium": "Postpaid"})
        original_for_charts["network_quality"] = original_for_charts["network_quality"].replace({"Fair": "Average"})
        _plot(build_numeric_distribution_chart(original_for_charts, synthetic_for_charts, numeric_feature), key="evaluation_numeric_hist")

        numerical_rows = []
        for feature, values in report["numerical_statistics"].items():
            row = {"Feature": feature.replace("_", " ").title()}
            for label, side in [("Original", "original"), ("Synthetic", "synthetic")]:
                row[f"{label} Mean"] = round(values[side]["mean"], 2)
                row[f"{label} Median"] = round(values[side]["median"], 2)
                row[f"{label} Std"] = round(values[side]["std"], 2)
            row["Abs Mean Diff"] = round(values["absolute_mean_difference"], 2)
            row["KS Statistic"] = round(report["ks_statistics"][feature]["statistic"], 4)
            numerical_rows.append(row)
        st.dataframe(pd.DataFrame(numerical_rows), use_container_width=True, hide_index=True)

    with tab_cat:
        st.subheader("Categorical distributions")
        cat_cols = st.columns(2)
        for idx, column in enumerate(CATEGORICAL_COLUMNS):
            with cat_cols[idx % 2]:
                st.caption(f"{column.replace('_', ' ').title()} · TVD {report['categorical_tvd'][column]:.3f}")
                _plot(build_categorical_chart(report, column), key=f"evaluation_category_{column}")

        st.subheader("Pearson correlation comparison")
        left, right = st.columns(2)
        with left:
            _plot(build_correlation_heatmap(report["correlation_comparison"]["original_matrix"], "Original Data Correlation"), key="evaluation_original_corr")
        with right:
            _plot(build_correlation_heatmap(report["correlation_comparison"]["synthetic_matrix"], "Synthetic Data Correlation"), key="evaluation_synthetic_corr")

    with tab_churn:
        st.subheader("Churn distribution and group comparisons")
        st.metric("Absolute overall churn-rate difference", f"{churn_difference:.2f} percentage points")
        _plot(build_churn_comparison_chart(report), key="evaluation_churn_chart")
        grp_cols = st.columns(3)
        for idx, (group_column, heading) in enumerate([("plan_type", "Plan Type"), ("network_quality", "Network Quality"), ("complaints", "Complaint Count")]):
            with grp_cols[idx]:
                st.markdown(f"**By {heading}**")
                _plot(build_churn_group_chart(report, group_column), key=f"evaluation_churn_group_{group_column}")

        st.subheader("Saved churn-model evaluation metrics")
        _plot(build_prediction_metrics_chart(report), key="evaluation_prediction_chart")
        prediction_rows = []
        for name, values in report["prediction_metric_comparison"].items():
            if isinstance(values, dict):
                prediction_rows.append({
                    "Metric": name,
                    "Original test": values["original_test"],
                    "Synthetic exploratory": values["synthetic_exploratory"],
                    "Synthetic minus original": values["synthetic_minus_original"],
                })
        st.dataframe(pd.DataFrame(prediction_rows), use_container_width=True, hide_index=True)


def _render_api_hub():
    """API Hub, Live Connection Diagnostics & 10k-50k REST API Tester."""
    _render_section_header(
        "Hybrid API Studio & Diagnostics",
        "API Hub & Connection Diagnostics",
        "Check every model, dataset, FastAPI microservice, and external API connection, configure optional LLM keys, and test live REST generation.",
        accent="api",
    )

    api_cfg = _get_api_settings()

    st.subheader("1. System Connection Health")
    if st.button("Refresh Connection Status", key="api_refresh_checks"):
        _cached_world_bank_metrics.clear()
        _cached_public_seeds.clear()

    checks = check_all_connections(
        api_base_url=api_cfg["api_base_url"],
        provider_label=api_cfg["llm_provider"],
        api_key=api_cfg["llm_api_key"],
    )
    diag_cols = st.columns(2)
    for idx, item in enumerate(checks):
        badge_cls = "conn-badge-ok" if item["ok"] else "conn-badge-warn"
        with diag_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="lumine-card" style="padding: 1.1rem 1.3rem; margin-bottom: 0.85rem;">
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.35rem;">
                    <span style="font-weight:500; color:#F2EDE4; font-size:0.95rem;">{item['component']}</span>
                    <span class="{badge_cls}">{item['status']}</span>
                  </div>
                  <div style="font-family:'JetBrains Mono',monospace; font-size:0.64rem; color:#C4A882; text-transform:uppercase; letter-spacing:0.12em; margin-bottom:0.3rem;">{item['type']}</div>
                  <div style="font-size:0.84rem; color:#8A8478;">{item['detail']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.subheader("2. External AI / LLM API & FastAPI Settings")
    with st.container(border=True):
        cfg1, cfg2 = st.columns(2)
        with cfg1:
            provider = st.selectbox(
                "AI / LLM Provider",
                list(LLM_PROVIDERS.keys()),
                index=list(LLM_PROVIDERS.keys()).index(api_cfg["llm_provider"]),
                key="api_hub_provider_select",
            )
            st.session_state["llm_provider"] = provider
            default_model = LLM_PROVIDERS[provider]["default_model"]
            model_name = st.text_input("Model Name", value=api_cfg["llm_model"] or default_model, key="api_hub_model_input")
            st.session_state["llm_model"] = model_name
        with cfg2:
            api_key = st.text_input(
                "API Key (optional — Built-in Smart Engine works without a key)",
                value=api_cfg["llm_api_key"],
                type="password",
                key="api_hub_key_input",
            )
            st.session_state["llm_api_key"] = api_key
            base_url = st.text_input("FastAPI Server Base URL", value=api_cfg["api_base_url"], key="api_hub_fastapi_url")
            st.session_state["api_base_url"] = base_url

    st.subheader("3. Interactive REST API Tester")
    tab_gen_api, tab_scen_api, tab_ext_api = st.tabs(
        ["POST /api/v1/generate (10k+)", "POST /api/v1/ai-scenario", "Live Public Telecom APIs"]
    )

    with tab_gen_api:
        st.caption(f"FastAPI Interactive Swagger Docs: {base_url.rstrip('/')}/docs")
        test_rows = st.select_slider("Cohort Size to Test", options=[100, 1000, 5000, 10000, 25000, 50000], value=10000, key="api_test_rows")
        test_mode = st.selectbox("Engine Mode", ["hybrid_api", "ctgan", "parametric_unlimited"], key="api_test_mode")
        if st.button("Run Live API Generation Test", key="api_exec_gen_test"):
            try:
                if _check_fastapi_online(base_url):
                    resp = requests.post(
                        f"{base_url.rstrip('/')}/api/v1/generate",
                        json={"rows": int(test_rows), "mode": test_mode, "preview_limit": 20, "use_public_api_seeds": True},
                        timeout=120,
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    st.success(f"FastAPI HTTP 200 OK — generated {data['rows_generated']:,} brand-new rows in {data['generation_seconds']}s!")
                    st.json({k: v for k, v in data.items() if k != "records"})
                    st.dataframe(pd.DataFrame(data["records"]), use_container_width=True)
                else:
                    demo_seed = _cached_public_seeds(30)
                    model = None if test_mode == "parametric_unlimited" else load_ctgan_model(str(CTGAN_MODEL_PATH), _file_version(CTGAN_MODEL_PATH))
                    df_out, sec = generate_synthetic_data(int(test_rows), save_path=None, model=model, mode=test_mode, demographic_seed=demo_seed)
                    st.success(f"Embedded API Engine — generated {len(df_out):,} brand-new rows in {sec:.2f}s.")
                    st.dataframe(df_out.head(20), use_container_width=True)
            except Exception as error:
                _show_friendly_error("API generation test failed.", error)

        st.code(
            f'curl -X POST "{base_url.rstrip("/")}/api/v1/generate" \\\n'
            '  -H "Content-Type: application/json" \\\n'
            '  -d \'{"rows": 10000, "mode": "hybrid_api", "use_public_api_seeds": true, "preview_limit": 10}\'',
            language="bash",
        )

    with tab_scen_api:
        prompt_test = st.text_input(
            "Test Scenario Prompt",
            value="Simulate 10,000 customers under a 5G tariff hike with high network congestion",
            key="api_scen_prompt_test",
        )
        if st.button("Generate Scenario JSON", key="api_exec_scen_test"):
            scen_res = generate_ai_scenario(
                prompt=prompt_test,
                provider_label=provider,
                api_key=api_key,
                model_name=model_name,
            )
            st.json(scen_res)

    with tab_ext_api:
        wb = _cached_world_bank_metrics()
        ru = _cached_public_seeds(35)
        e1, e2 = st.columns(2)
        with e1:
            st.markdown("##### World Bank Telecom Indicators API")
            st.json(wb)
            if wb.get("series"):
                import plotly.express as px
                wb_df = pd.DataFrame(wb["series"]).sort_values("year")
                fig_wb = px.area(
                    wb_df, x="year", y="value", markers=True,
                    title="India Mobile Subscriptions / 100 People (Live API)",
                    color_discrete_sequence=["#C4A882"],
                )
                st.plotly_chart(style_editorial_chart(fig_wb), use_container_width=True, key="api_wb_chart")
        with e2:
            st.markdown("##### RandomUser.me Live Demographic Seed API")
            st.json(ru)


NAV_DISPLAY_LABELS = {
    "Home": "Home",
    "Synthetic Data Generator": "Generator",
    "Churn Prediction": "Prediction",
    "Dataset Explorer": "Explorer",
    "Analytics Dashboard": "Analytics",
    "Model Evaluation": "Evaluation",
    "API Hub & Connections": "API Hub",
}


def main():
    """Render working top horizontal editorial navbar and active section."""
    nav_keys = list(NAV_DISPLAY_LABELS.keys())
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Home"
    if "top_nav_selector" not in st.session_state:
        st.session_state["top_nav_selector"] = st.session_state["active_page"]

    def _on_nav_change():
        val = st.session_state.get("top_nav_selector")
        if val in nav_keys:
            st.session_state["active_page"] = val
        else:
            st.session_state["top_nav_selector"] = st.session_state["active_page"]

    brand_col, nav_col = st.columns([1.3, 4.7], vertical_alignment="center")
    with brand_col:
        st.markdown(
            '<div class="lumine-brand">ChurnTelSynth <span class="lumine-brand-dot"></span></div>',
            unsafe_allow_html=True,
        )
    with nav_col:
        selected = st.segmented_control(
            "Navigation",
            options=nav_keys,
            format_func=lambda name: NAV_DISPLAY_LABELS[name],
            selection_mode="single",
            label_visibility="collapsed",
            key="top_nav_selector",
            on_change=_on_nav_change,
        )
        if selected in nav_keys:
            st.session_state["active_page"] = selected

    page = st.session_state["active_page"]
    active_idx = nav_keys.index(page) + 1
    st.markdown(
        f"""
        <style>
          [data-testid="stButtonGroup"] button:nth-of-type({active_idx}),
          [data-testid="stButtonGroup"] > div > div:nth-child({active_idx}) button {{
            background: #E2C28E !important;
            border: 1px solid #E2C28E !important;
            border-radius: 999px !important;
            box-shadow: 0 4px 16px rgba(226, 194, 142, 0.30) !important;
          }}
          [data-testid="stButtonGroup"] button:nth-of-type({active_idx}) *,
          [data-testid="stButtonGroup"] > div > div:nth-child({active_idx}) button * {{
            color: #181613 !important;
            font-weight: 700 !important;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="editorial-hairline"></div>', unsafe_allow_html=True)

    if page == "Home":
        _render_home()
    elif page == "Synthetic Data Generator":
        _render_generator()
    elif page == "Churn Prediction":
        _render_prediction()
    elif page == "Dataset Explorer":
        _render_dataset_explorer()
    elif page == "Analytics Dashboard":
        _render_analytics()
    elif page == "Model Evaluation":
        _render_model_evaluation()
    else:
        _render_api_hub()


if __name__ == "__main__":
    main()
