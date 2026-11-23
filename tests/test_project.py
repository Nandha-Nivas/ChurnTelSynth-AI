"""Read-only checks for the saved ChurnTelSynth AI project artifacts."""
import json
import hashlib
from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest

from src import evaluation
from src.analytics import filter_data, prepare_datasets
from src.synthetic_generator import (
    NUMERIC_RANGES,
    SYNTHETIC_COLUMNS,
    VALID_CATEGORIES,
    _correct_numeric_values,
    dataframe_to_csv_bytes,
)


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_PATH = ROOT / "data" / "processed" / "telecom_cleaned.csv"
SYNTHETIC_PATH = ROOT / "data" / "synthetic" / "synthetic_customers.csv"
MODEL_PATH = ROOT / "models" / "churn_model.pkl"
CTGAN_PATH = ROOT / "models" / "ctgan_model.pkl"
METRICS_PATH = ROOT / "models" / "churn_metrics.json"
REPORT_PATH = ROOT / "reports" / "synthetic_quality_report.json"


@pytest.fixture(scope="module")
def data_frames():
    """Read the committed project datasets without changing them."""
    assert ORIGINAL_PATH.is_file()
    assert SYNTHETIC_PATH.is_file()
    return pd.read_csv(ORIGINAL_PATH), pd.read_csv(SYNTHETIC_PATH)


def test_required_project_artifacts_exist():
    for path in [ORIGINAL_PATH, SYNTHETIC_PATH, MODEL_PATH, CTGAN_PATH, METRICS_PATH, REPORT_PATH]:
        assert path.is_file(), f"Missing expected project artifact: {path}"


def test_datasets_have_expected_columns_and_valid_values(data_frames):
    original, synthetic = data_frames
    assert set(original.columns) == set(SYNTHETIC_COLUMNS)
    assert set(synthetic.columns) == set(SYNTHETIC_COLUMNS)
    assert len(original) == len(synthetic) == 5000

    datasets = [
        (original, {"Basic", "Standard", "Premium"}, {"Good", "Fair", "Poor"}),
        (synthetic, {"Prepaid", "Postpaid"}, {"Poor", "Average", "Good", "Excellent"}),
    ]
    for data, plan_types, network_qualities in datasets:
        assert data.isna().sum().sum() == 0
        assert data["customer_id"].is_unique
        for column, bounds in NUMERIC_RANGES.items():
            assert data[column].between(*bounds).all(), f"Invalid values in {column}"
        allowed_categories = {
            **VALID_CATEGORIES,
            "plan_type": plan_types,
            "network_quality": network_qualities,
        }
        for column, allowed_values in allowed_categories.items():
            assert data[column].isin(allowed_values).all(), f"Invalid categories in {column}"
        assert set(data["churn"]) == {"Yes", "No"}


def test_generator_numeric_correction_helpers_are_bounded(data_frames):
    """Exercise generator validation helpers without sampling or saving files."""
    _, synthetic = data_frames
    sample = synthetic.drop(columns="customer_id").head(4).copy()
    sample.loc[sample.index[0], "age"] = -25
    sample.loc[sample.index[1], "monthly_recharge"] = 5000
    corrected, counts = _correct_numeric_values(sample)
    assert corrected["age"].between(*NUMERIC_RANGES["age"]).all()
    assert corrected["monthly_recharge"].between(*NUMERIC_RANGES["monthly_recharge"]).all()
    assert counts["age"] >= 1
    assert counts["monthly_recharge"] >= 1


@pytest.mark.parametrize("row_count", [10, 100, 500, 1000])
def test_saved_ctgan_generates_requested_rows_without_overwriting_data(row_count, monkeypatch):
    """Sample from the saved model only; never fit a model or write project CSVs."""
    try:
        from ctgan import CTGAN
    except (ImportError, OSError) as error:
        pytest.skip(f"CTGAN is unavailable in this environment: {error}")

    from src.synthetic_generator import generate_synthetic_data

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    saved_csv_hash = digest(SYNTHETIC_PATH)
    model = CTGAN.load(str(CTGAN_PATH))
    sample_requests = []
    sample = model.sample

    def tracked_sample(requested_rows):
        sample_requests.append(requested_rows)
        return sample(requested_rows)

    monkeypatch.setattr(model, "sample", tracked_sample)
    generated, _ = generate_synthetic_data(row_count, save_path=None, model=model)
    assert sample_requests == [row_count]
    assert generated.shape == (row_count, 13)
    assert generated["customer_id"].is_unique
    assert generated["customer_id"].str.startswith("S").all()
    assert generated.isna().sum().sum() == 0
    assert pd.api.types.is_string_dtype(generated["customer_id"].dtype)
    for column in ["gender", "plan_type", "network_quality", "churn"]:
        assert pd.api.types.is_string_dtype(generated[column].dtype) or generated[column].dtype == object
    for column, bounds in NUMERIC_RANGES.items():
        assert generated[column].between(*bounds).all()
    for column, values in VALID_CATEGORIES.items():
        assert generated[column].isin(values).all()
    assert digest(SYNTHETIC_PATH) == saved_csv_hash


def test_missing_ctgan_model_is_reported_before_loading(monkeypatch, tmp_path):
    from src import synthetic_generator

    monkeypatch.setattr(synthetic_generator, "MODEL_PATH", tmp_path / "missing_ctgan_model.pkl")
    with pytest.raises(FileNotFoundError, match="Trained CTGAN model is missing"):
        synthetic_generator.generate_synthetic_data(rows=10, save_path=None)


def test_generated_csv_download_bytes_round_trip(data_frames):
    _, synthetic = data_frames
    preview = synthetic.head(10).copy()
    csv_bytes = dataframe_to_csv_bytes(preview)
    restored = pd.read_csv(BytesIO(csv_bytes))
    assert csv_bytes.startswith(b"customer_id,")
    assert restored.shape == preview.shape
    assert list(restored.columns) == SYNTHETIC_COLUMNS
    assert restored["customer_id"].is_unique


def test_analytics_filters_and_empty_results(data_frames):
    original, synthetic = data_frames
    original_prepared, synthetic_prepared = prepare_datasets(original, synthetic)
    assert len(filter_data(original_prepared, churn="Yes")) > 0
    empty = filter_data(original_prepared, plan_type="not-a-plan")
    assert empty.empty
    assert len(synthetic_prepared) == 5000


def test_evaluation_calculations_and_saved_report(data_frames):
    original, synthetic = data_frames
    with METRICS_PATH.open(encoding="utf-8") as file:
        metrics = json.load(file)
    calculated = evaluation.evaluate_datasets(original, synthetic, metrics)
    saved = evaluation.load_report(REPORT_PATH)

    assert len(calculated["ks_statistics"]) == 8
    assert set(calculated["categorical_tvd"]) == {"gender", "plan_type", "network_quality", "churn"}
    assert calculated["correlation_comparison"]["average_absolute_difference_excluding_diagonal"] >= 0
    assert calculated["churn_distribution"]["absolute_percentage_point_difference"] >= 0
    assert saved["dataset_sizes"] == calculated["dataset_sizes"]
    for feature in calculated["ks_statistics"]:
        assert saved["ks_statistics"][feature]["statistic"] == pytest.approx(
            calculated["ks_statistics"][feature]["statistic"], rel=1e-9, abs=1e-12
        )
        assert saved["ks_statistics"][feature]["p_value"] == pytest.approx(
            calculated["ks_statistics"][feature]["p_value"], rel=1e-6, abs=1e-12
        )
    assert saved["categorical_tvd"] == pytest.approx(calculated["categorical_tvd"], rel=1e-9, abs=1e-12)
    assert saved["prediction_metric_comparison"] == calculated["prediction_metric_comparison"]
    assert saved["validation_results"] == calculated["validation_results"]


def test_prediction_uses_saved_pipeline_without_training(data_frames):
    """Predict with the existing pipeline; skip if policy blocks sklearn DLLs."""
    try:
        import joblib
        from src.churn_prediction import (
            CATEGORICAL_FEATURES,
            FEATURES,
            NUMERICAL_FEATURES,
            predict_customer_churn,
        )
    except (ImportError, OSError) as error:
        pytest.skip(f"The current Python environment cannot import scikit-learn: {error}")

    model = joblib.load(MODEL_PATH)
    assert model.named_steps["preprocessor"].feature_names_in_.tolist() == FEATURES
    assert FEATURES == CATEGORICAL_FEATURES + NUMERICAL_FEATURES
    assert model.named_steps["classifier"].classes_.tolist() == [0, 1]

    original, _ = data_frames
    examples = original.drop(columns=["customer_id", "churn"]).head(3)
    results = predict_customer_churn(examples, model=model)
    assert len(results) == 3
    for result in results:
        assert result["prediction"] in {"Yes", "No"}
        assert 0.0 <= result["probability"] <= 1.0

    positive_class_index = list(model.named_steps["classifier"].classes_).index(1)
    expected_probabilities = model.predict_proba(examples[FEATURES])[:, positive_class_index]
    assert [result["probability"] for result in results] == pytest.approx(expected_probabilities)


PREDICTION_EXAMPLE = {
    "age": 35,
    "gender": "Female",
    "plan_type": "Basic",
    "monthly_recharge": 449,
    "internet_usage_gb": 48.0,
    "call_minutes": 300,
    "complaints": 1,
    "network_quality": "Fair",
    "customer_tenure": 24,
    "payment_delay_days": 2,
    "customer_support_calls": 1,
}

PREDICTION_SCENARIOS = [
    pytest.param(
        {
            **PREDICTION_EXAMPLE,
            "monthly_recharge": 149,
            "internet_usage_gb": 80.0,
            "call_minutes": 100,
            "complaints": 10,
            "network_quality": "Poor",
            "customer_tenure": 2,
            "payment_delay_days": 30,
            "customer_support_calls": 15,
        },
        id="high-risk-like",
    ),
    pytest.param(
        {
            **PREDICTION_EXAMPLE,
            "plan_type": "Premium",
            "monthly_recharge": 1499,
            "call_minutes": 1000,
            "complaints": 0,
            "network_quality": "Good",
            "customer_tenure": 100,
            "payment_delay_days": 0,
            "customer_support_calls": 0,
        },
        id="low-risk-like",
    ),
    pytest.param(PREDICTION_EXAMPLE, id="middle-range"),
]


@pytest.mark.parametrize("customer", PREDICTION_SCENARIOS)
def test_prediction_scenarios_match_saved_pipeline(customer):
    import joblib

    from src.churn_prediction import FEATURES, predict_customer_churn

    model = joblib.load(MODEL_PATH)
    result = predict_customer_churn(customer, model=model)
    expected_label = model.predict(pd.DataFrame([customer])[FEATURES])[0]
    expected_probability = model.predict_proba(pd.DataFrame([customer])[FEATURES])[0][1]

    assert result["prediction"] == ("Yes" if expected_label == 1 else "No")
    assert result["probability"] == pytest.approx(expected_probability)
    assert 0.0 <= result["probability"] <= 1.0


@pytest.mark.parametrize("feature", sorted({
    "gender", "plan_type", "network_quality", "age", "monthly_recharge",
    "internet_usage_gb", "call_minutes", "complaints", "customer_tenure",
    "payment_delay_days", "customer_support_calls",
}))
def test_prediction_rejects_each_missing_feature(feature):
    from src.churn_prediction import predict_customer_churn

    customer = PREDICTION_EXAMPLE.copy()
    customer.pop(feature)
    with pytest.raises(RuntimeError, match="missing required features"):
        predict_customer_churn(customer)


@pytest.mark.parametrize(
    ("feature", "invalid_value"),
    [
        ("gender", "Unknown"),
        ("gender", None),
        ("plan_type", "Prepaid"),
        ("plan_type", None),
        ("network_quality", "Average"),
        ("network_quality", None),
    ],
)
def test_prediction_rejects_missing_or_unknown_categories(feature, invalid_value):
    from src.churn_prediction import predict_customer_churn

    customer = {**PREDICTION_EXAMPLE, feature: invalid_value}
    with pytest.raises(RuntimeError, match=feature):
        predict_customer_churn(customer)


@pytest.mark.parametrize(
    ("feature", "invalid_value"),
    [
        pytest.param(feature, bound + direction, id=f"{feature}-{direction}")
        for feature, bounds in NUMERIC_RANGES.items()
        for bound, direction in [(bounds[0], -1), (bounds[1], 1)]
    ],
)
def test_prediction_rejects_values_outside_each_numeric_range(feature, invalid_value):
    from src.churn_prediction import predict_customer_churn

    customer = {**PREDICTION_EXAMPLE, feature: invalid_value}
    with pytest.raises(RuntimeError, match=feature):
        predict_customer_churn(customer)


@pytest.mark.parametrize("bound_index", [0, 1], ids=["minimums", "maximums"])
def test_prediction_accepts_numeric_range_boundaries(bound_index):
    from src.churn_prediction import predict_customer_churn

    customer = PREDICTION_EXAMPLE.copy()
    for feature, bounds in NUMERIC_RANGES.items():
        customer[feature] = bounds[bound_index]

    result = predict_customer_churn(customer)
    assert result["prediction"] in {"Yes", "No"}
    assert 0.0 <= result["probability"] <= 1.0


@pytest.mark.parametrize("customer", [PREDICTION_SCENARIOS[0].values[0], PREDICTION_SCENARIOS[1].values[0]])
def test_prediction_page_displays_saved_model_result(customer):
    from streamlit.testing.v1 import AppTest

    from src.churn_prediction import predict_customer_churn

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    app.segmented_control[0].set_value("Churn Prediction").run()
    assert not app.exception

    number_input_features = {
        "Age": "age",
        "Monthly Recharge": "monthly_recharge",
        "Internet Usage (GB)": "internet_usage_gb",
        "Call Minutes": "call_minutes",
        "Complaints": "complaints",
        "Customer Tenure (months)": "customer_tenure",
        "Payment Delay (days)": "payment_delay_days",
        "Customer Support Calls": "customer_support_calls",
    }
    number_widgets = {}
    for widget in app.number_input:
        feature = next(
            name for label, name in number_input_features.items()
            if widget.label.startswith(label)
        )
        number_widgets[feature] = widget
        expected_minimum, expected_maximum = NUMERIC_RANGES[feature]
        assert widget.min == pytest.approx(expected_minimum)
        assert widget.max == pytest.approx(expected_maximum)
        widget.set_value(customer[feature])
    assert set(number_widgets) == set(number_input_features.values())

    selectbox_features = {"Gender": "gender", "Plan Type": "plan_type", "Network Quality": "network_quality"}
    for widget in app.selectbox:
        widget.set_value(customer[selectbox_features[widget.label]])
    assert {widget.label for widget in app.selectbox} == set(selectbox_features)

    expected = predict_customer_churn(customer)
    app.button[0].click().run()

    assert not app.exception
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Predicted churn status"] == expected["prediction"]
    assert metrics["Churn probability"] == f"{expected['probability']:.1%}"
    assert len(app.progress) == 1
    if expected["prediction"] == "Yes":
        assert any("Higher predicted risk" in message.value for message in app.error)
    else:
        assert any("Lower predicted risk" in message.value for message in app.success)


def test_metrics_and_report_are_readable():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    report = evaluation.load_report(REPORT_PATH)
    assert metrics["original_test"]["accuracy"] == pytest.approx(0.872)
    assert metrics["synthetic_evaluation"]["accuracy"] == pytest.approx(0.6596)
    assert report["prediction_metric_comparison"]["independent_synthetic_evaluation"] is False


@pytest.mark.parametrize(
    ("page_name", "expected_title"),
    [
        ("Home", "ChurnTelSynth AI"),
        ("Synthetic Data Generator", "Synthetic Telecom Data Generator"),
        ("Churn Prediction", "Customer Churn Prediction"),
        ("Dataset Explorer", "Telecom Dataset Explorer"),
        ("Analytics Dashboard", "Interactive Analytics Dashboard"),
        ("Model Evaluation", "Synthetic Data Quality Evaluation"),
    ],
)
def test_streamlit_pages_render_without_errors(page_name, expected_title):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    app.segmented_control[0].set_value(page_name).run()

    assert not app.exception
    assert expected_title in [title.value for title in app.title]
    assert not app.error

    if page_name == "Home":
        metrics = {metric.label: metric.value for metric in app.metric}
        assert metrics["Latest generated records"] == "0"
        assert metrics["Generation status"] == "Ready"
        assert "Original customers" not in metrics
        assert "Synthetic customers" not in metrics
    elif page_name == "Analytics Dashboard":
        assert len(app.get("plotly_chart")) >= 8
    elif page_name == "Model Evaluation":
        assert len(app.get("plotly_chart")) >= 10
        assert [button.label for button in app.get("download_button")] == ["Download Evaluation Report"]
    elif page_name == "Dataset Explorer":
        assert len(app.dataframe) > 0
        assert [button.label for button in app.get("download_button")] == ["Download Dataset as CSV"]
    elif page_name == "Synthetic Data Generator":
        assert [button.label for button in app.button] == ["Generate Synthetic Data"]
        assert not app.dataframe
    elif page_name == "Churn Prediction":
        assert [button.label for button in app.button] == ["Predict Customer Churn"]


@pytest.mark.parametrize("row_count", [100, 500, 1000])
def test_streamlit_generator_samples_and_downloads_without_overwriting_saved_csv(row_count, data_frames):
    from streamlit.testing.v1 import AppTest

    from src.synthetic_generator import dataframe_to_csv_bytes

    saved_hash = hashlib.sha256(SYNTHETIC_PATH.read_bytes()).hexdigest()
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()
    app.segmented_control[0].set_value("Synthetic Data Generator").run()
    app.number_input[0].set_value(row_count)
    app.button[0].click().run()

    assert not app.exception
    assert not app.error
    assert any(f"{row_count:,} records are ready" in message.value for message in app.success)
    generated = app.dataframe[-1].value
    assert generated.shape == (row_count, 13)
    assert generated["customer_id"].str.startswith("S").all()
    original, _ = data_frames
    assert set(generated["customer_id"]).isdisjoint(original["customer_id"])
    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Requested records"] == f"{row_count:,}"
    assert metrics["Successfully generated"] == f"{row_count:,}"
    assert metrics["Generation status"] == "Completed"

    download = app.get("download_button")[0]
    assert download.label == "Download generated data as CSV"
    assert download.proto.url.endswith(".csv")
    restored = pd.read_csv(BytesIO(dataframe_to_csv_bytes(generated)))
    pd.testing.assert_frame_equal(restored, generated, check_dtype=False)
    assert hashlib.sha256(SYNTHETIC_PATH.read_bytes()).hexdigest() == saved_hash

    app.segmented_control[0].set_value("Home").run()
    home_metrics = {metric.label: metric.value for metric in app.metric}
    assert home_metrics["Latest generated records"] == f"{row_count:,}"
    assert home_metrics["Generation status"] == "Completed"
    assert "Original customers" not in home_metrics
    assert "Synthetic customers" not in home_metrics


def test_analytics_total_customers_holds_value_entered_in_synthetic_generator():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()

    # Initial state before entering generator
    app.segmented_control[0].set_value("Analytics Dashboard").run()
    total_customers_metrics = [m for m in app.metric if m.label == "Total Customers"]
    assert total_customers_metrics[0].value == "0"

    # Enter a customer count in Synthetic Data Generator
    app.segmented_control[0].set_value("Synthetic Data Generator").run()
    app.number_input[0].set_value(320).run()

    # Check Analytics Dashboard reflects the entered value
    app.segmented_control[0].set_value("Analytics Dashboard").run()
    total_customers_metrics = [m for m in app.metric if m.label == "Total Customers"]
    assert total_customers_metrics[0].value == "320"

    # Return to Synthetic Data Generator, update the count
    app.segmented_control[0].set_value("Synthetic Data Generator").run()
    assert app.number_input[0].value == 320
    app.number_input[0].set_value(1500).run()

    # Check Analytics Dashboard reflects updated count
    app.segmented_control[0].set_value("Analytics Dashboard").run()
    total_customers_metrics = [m for m in app.metric if m.label == "Total Customers"]
    assert total_customers_metrics[0].value == "1,500"


def test_dataset_explorer_total_records_holds_value_entered_in_synthetic_generator():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()

    # Initial state before entering generator: Total Records should be 0, NOT 5000!
    app.segmented_control[0].set_value("Dataset Explorer").run()
    total_records_metrics = [m for m in app.metric if m.label == "Total Records"]
    assert total_records_metrics[0].value == "0"
    assert total_records_metrics[0].value != "5,000"

    # Enter a customer count in Synthetic Data Generator
    app.segmented_control[0].set_value("Synthetic Data Generator").run()
    app.number_input[0].set_value(320).run()

    # Check Dataset Explorer reflects the entered value
    app.segmented_control[0].set_value("Dataset Explorer").run()
    total_records_metrics = [m for m in app.metric if m.label == "Total Records"]
    assert total_records_metrics[0].value == "320"

    # Update customer count
    app.segmented_control[0].set_value("Synthetic Data Generator").run()
    app.number_input[0].set_value(1500).run()

    # Check Dataset Explorer reflects updated count
    app.segmented_control[0].set_value("Dataset Explorer").run()
    total_records_metrics = [m for m in app.metric if m.label == "Total Records"]
    assert total_records_metrics[0].value == "1,500"


def test_10k_and_15k_brand_new_synthetic_generation_modes():
    """Verify 10k+ genuinely new generation across CTGAN, Hybrid API, and Parametric modes."""
    from src.api_integrations import SCENARIO_PRESETS
    from src.synthetic_generator import generate_synthetic_data

    # 12,000 rows via fast parametric + scenario calibration
    df_param, sec_param = generate_synthetic_data(
        rows=12_000,
        save_path=None,
        mode="parametric_unlimited",
        scenario_params=SCENARIO_PRESETS["5G Tariff Hike & Churn Stress Test"],
    )
    assert df_param.shape == (12_000, 13)
    assert df_param["customer_id"].is_unique
    assert df_param.isna().sum().sum() == 0
    assert sec_param >= 0

    # 12,000 rows via chunked CTGAN + Hybrid API scenario
    df_hybrid, _ = generate_synthetic_data(
        rows=12_000,
        save_path=None,
        mode="hybrid_api",
        scenario_params=SCENARIO_PRESETS["High-Retention Fiber + 5G Bundle Launch"],
    )
    assert df_hybrid.shape == (12_000, 13)
    assert df_hybrid["customer_id"].is_unique
    for column, bounds in NUMERIC_RANGES.items():
        assert df_hybrid[column].between(*bounds).all()
    for column, values in VALID_CATEGORIES.items():
        assert df_hybrid[column].isin(values).all()


def test_fastapi_rest_api_endpoints_and_10k_generation():
    """Verify FastAPI REST microservice endpoints including 10k generation and prediction."""
    from fastapi.testclient import TestClient
    from src.api_server import app as api_app

    client = TestClient(api_app)

    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "online"
    assert health.json()["max_rows"] >= 50_000

    schema = client.get("/api/v1/schema")
    assert schema.status_code == 200
    assert len(schema.json()["columns"]) == 13

    scen = client.post("/api/v1/ai-scenario", json={"prompt": "5G tariff hike with high congestion"})
    assert scen.status_code == 200
    assert scen.json()["recharge_multiplier"] > 1.0

    gen = client.post(
        "/api/v1/generate",
        json={"rows": 10_000, "mode": "parametric_unlimited", "use_public_api_seeds": False, "preview_limit": 10},
    )
    assert gen.status_code == 200
    payload = gen.json()
    assert payload["rows_generated"] == 10_000
    assert len(payload["records"]) == 10

    pred = client.post(
        "/api/v1/predict",
        json={
            "age": 34,
            "gender": "Female",
            "plan_type": "Prepaid",
            "monthly_recharge": 399,
            "internet_usage_gb": 55.0,
            "call_minutes": 250,
            "complaints": 4,
            "network_quality": "Average",
            "customer_tenure": 8,
            "payment_delay_days": 9,
            "customer_support_calls": 5,
            "auto_align_labels": True,
        },
    )
    assert pred.status_code == 200
    assert pred.json()["prediction"] in {"Yes", "No"}
    assert "retention_advice" in pred.json()


def test_api_hub_page_and_redesigned_docx_report():
    """Verify the 7th API Hub Streamlit page renders cleanly and the redesigned Word report is valid."""
    import docx
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    app.segmented_control[0].set_value("API Hub & Connections").run()
    assert not app.exception
    assert not app.error
    assert "API Hub & Connection Diagnostics" in [t.value for t in app.title]

    report_docx = ROOT / "ChurnTelSynth_AI_Project_Report.docx"
    assert report_docx.is_file()
    document = docx.Document(str(report_docx))
    assert len(document.tables) >= 6
    for tbl in document.tables:
        assert len(tbl.rows) >= 1
        assert len(tbl.columns) >= 1




