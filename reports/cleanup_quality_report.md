# ChurnTelSynth AI Cleanup and Quality Report

**Review date:** 2026-11-16  
**Scope:** Existing project cleanup and verification only. No model was retrained.

## Project structure

### Before cleanup

```text
app.py
requirements.txt
.streamlit/config.toml
src/
  __init__.py
  analytics.py
  churn_prediction.py
  ctgan_training.py
  data_generator.py
  data_preprocessing.py
  evaluation.py
  synthetic_generator.py
data/
  raw/telecom_customers.csv
  processed/telecom_cleaned.csv
  processed/telecom_ctgan_ready.csv
  synthetic/synthetic_customers.csv
models/
  churn_model.pkl
  ctgan_model.pkl
  churn_metrics.json
  feature_importance.html
  feature_importance.png
reports/
  final_test_report.md
  synthetic_quality_report.json
tests/test_project.py
docs/
  DEMO_GUIDE.md
  PROJECT_SUMMARY.md
```

Three virtual environments (`.venv`, `.venv_linux`, and `.venv312`) and generated Python/pytest caches were also present. The environments were preserved.

### After cleanup

The functional structure above remains intact. `src/schema.py` was added to hold the shared numeric feature ranges, and this report was added to `reports/`. Generated Python bytecode and pytest cache directories were removed after this report had been created. No original data, model, metrics, or other reports were deleted.

## Duplicate and temporary file review

- No byte-identical duplicate files were found in source, datasets, models, documentation, or configuration files.
- The raw CSV and cleaned CSV contain equal values. They are retained because they are distinct stages and the raw source is explicitly protected.
- The cleaned CSV with `customer_id` removed equals the CTGAN-ready CSV. Both are retained because the latter is the model input artifact.
- The original and synthetic datasets differ. The CTGAN and churn model artifacts differ. The feature-importance HTML and PNG are complementary outputs.
- README, project summary, demo guide, and final test report serve different purposes and were retained.
- No backup or temporary data/model files were found.
- Only generated `.pytest_cache` and `__pycache__` directories were removed.

## Code and dependency cleanup

- Centralized numeric input ranges in `src/schema.py`; preprocessing, synthetic generation, churn validation, evaluation, and Streamlit inputs now share them.
- Updated `.gitignore` to exclude all `.venv*` project environments and `.pytest_cache`.
- No duplicate functions/classes with identical behavior were found; similarly named `main` functions are separate module entry points.
- No dependency was removed. All 12 declared packages support direct project or test imports/features: Streamlit, Pandas, NumPy, CTGAN, PyTorch, scikit-learn, Plotly, Matplotlib, Joblib, SciPy, Pillow, and pytest.
- `pip check` reported no broken requirements. The installed PyTorch build is CPU-only (`2.15.0+cpu`); CUDA is unavailable, so CPU operation is confirmed.

## Bugs fixed

1. The analytics network-quality chart reused the sidebar filter's Streamlit key. It now has a distinct key, and the dashboard renders without chart errors.
2. The dataset test applied synthetic plan/network labels to the original dataset. It now checks each dataset against its own documented categories.
3. Reusing shared numeric bounds for the decimal internet-usage widget required float-typed bounds. This was corrected and the page tests cover the widget.

## Machine-learning and data checks

- Saved CTGAN model loaded and generated validated 10-, 100-, 500-, and 1,000-row samples in tests. The generator page also generated a 10-row preview.
- Saved churn model loaded as a scikit-learn pipeline with preprocessing and Random Forest steps. Its 11 input features match the prediction helper's feature order.
- Prediction tests covered all required fields, numeric bounds, invalid/missing values, predictions/probabilities, and two scenario profiles. Observed scenario results: high-risk-like **Yes / 96%**; low-risk-like **No / 3%**. These are model outputs, not guarantees.
- Evaluation tests recomputed metrics and compared them with the saved quality report.
- Known limitation: CTGAN was trained on the full original dataset, including rows used in the classifier test split. Synthetic classifier evaluation is therefore exploratory, not independent. No retraining was performed.

## Streamlit pages

| Page | Result |
| --- | --- |
| Home | Rendered; dataset/model metrics loaded. |
| Synthetic Data Generator | Rendered; generated a 10-row preview, exposed CSV download, and preserved the saved CSV. |
| Churn Prediction | Rendered; both scenario submissions showed prediction, probability, and progress indicator. |
| Dataset Explorer | Rendered tables, filters, and CSV download control. |
| Analytics Dashboard | Rendered charts and filters without errors after the key fix. |
| Model Evaluation | Rendered evaluation tables/charts, expected leakage warning, and report download control. |

Page rendering and interactions were exercised with Streamlit `AppTest`. The running application also returned HTTP 200 and a healthy Streamlit health endpoint.

## Automated verification

- `python -m pytest -q`: **60 passed**.
- Python compilation: **11 project Python files compiled successfully**.
- `python -m pip check`: **No broken requirements found**.
- Streamlit HTTP health: **OK**.

## Remaining issues

- The original and cleaned CSVs are value-identical, and the cleaned and CTGAN-ready pair are also value-identical after dropping the customer ID. Both pairs are intentionally retained because each file is an input/output stage referenced by the project.
- CTGAN/test data leakage remains documented; addressing it requires retraining/re-evaluation and is outside this cleanup.
- No files were removed if they could affect project data, models, reports, documentation, or runtime behavior.

## Launch

From the project directory in PowerShell:

```powershell
.\.venv312\Scripts\Activate.ps1
python -m streamlit run app.py
```

The existing documented setup for another environment remains available in `README.md`.
