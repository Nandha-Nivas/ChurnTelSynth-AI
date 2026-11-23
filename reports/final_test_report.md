# Final Test Report — ChurnTelSynth AI

**Date:** 2026-11-15

This report distinguishes checks that ran successfully from those blocked or not verified. No CTGAN or Random Forest training was run. Test generation was requested with `save_path=None` in the automated test design; the actual sampling attempts in this environment failed before loading the model.

| Test | Expected result | Actual result | Status |
| --- | --- | --- | --- |
| Project structure and saved artifacts | Required modules, datasets, models, metrics, and report exist | File inventory confirmed the required existing artifacts. Step 10 added tests and documentation files. | Pass |
| Python syntax compilation | App, source modules, and tests compile | `python -m compileall -q app.py src tests` completed without syntax errors. | Pass |
| Dataset schema and quality | Each dataset has 5,000 rows, 13 columns, no missing values or duplicate IDs, valid ranges and Yes/No labels | Checked with system Python: both CSVs passed all listed checks. Categorical values matched the saved generator vocabularies. | Pass |
| Saved model metrics | Website/report values match `models/churn_metrics.json` | JSON comparison confirmed original accuracy 0.8720 and exploratory synthetic accuracy 0.6596; the report also matches saved metrics. | Pass |
| Quality report readability and consistency | JSON parses and agrees with saved data/metrics | JSON loaded successfully; dataset counts, KS/TVD sections, and prediction metrics matched the existing files. | Pass |
| Saved churn pipeline predictions | Saved model returns Yes/No and probability from 0 to 1 | System Python loaded the saved pipeline and predicted three customers. Probabilities were in range. | Pass, with warning |
| Invalid churn input | Out-of-range input is rejected | An age of 200 was rejected by `predict_customer_churn()`. | Pass |
| Missing churn model handling | Missing model gives a handled error | Temporarily pointed the function to a nonexistent model path; `FileNotFoundError` was returned and the path was restored. | Pass |
| CTGAN generation at 100, 500, and 1,000 rows | Saved CTGAN model produces validated samples without changing the saved CSV | Each requested run stopped during Pandas import: organizational Application Control blocked `pyarrow._compute`. No generated output was written. | Blocked |
| `python -m pytest` | Automated test suite executes | Attempted, but pytest is not installed. Installing it failed because the package index could not resolve (`getaddrinfo failed`). Tests are present in `tests/test_project.py`. | Not run |
| `python -m src.evaluation` | Recompute and save evaluation report | Attempted, but the current project environment hit the same blocked PyArrow DLL while importing Pandas. The existing Step 9 JSON report remains readable and consistent. | Blocked |
| Streamlit app launch and browser checks | App serves and all six pages work in browser | Streamlit command remained active in a process session, but a browser/HTTP response was not verified. Local socket access was denied. Computer Use also stopped because Windows could not determine the current browser URL confidently. | Not verified |
| Source dataset/model preservation | Testing does not overwrite saved datasets or models | Test code uses read-only fixtures; CTGAN attempts failed before sampling or writing. No training command was run. | Pass by workflow; sampling itself unverified |

## Prediction warning

The saved model was created with scikit-learn 1.9.1 and loaded with system scikit-learn 1.9.0. The predictions succeeded, but scikit-learn emitted `InconsistentVersionWarning`; use the project's matching dependency version in an approved environment for a clean compatibility check.

## Fixes applied during Step 10

- Added range and category validation to the reusable churn prediction function.
- Made CTGAN import lazy and added clearer messages when its dependencies are blocked.
- Added a dark blue responsive theme, clearer page messages, expandable technical details, and empty-filter feedback.
- Changed Model Evaluation to load the saved quality report instead of recomputing it every time the page opens.
- Added read-only pytest coverage, added pytest to `requirements.txt`, and wrote the final README, demo guide, and project summary.

## Remaining limitations

This managed environment cannot currently run pytest or load the native PyArrow/CTGAN stack because of network and Application Control restrictions. Do not disable Windows security controls. Run the commands below in an approved Python environment before claiming full live website and CTGAN generation verification:

```powershell
python -m pip install -r requirements.txt
python -m pytest
python -m src.evaluation
python -m streamlit run app.py
```

The original dataset is simulated. CTGAN was trained on the full original dataset, numerical clipping and category mappings can affect comparisons, and the synthetic churn evaluation is not an independent generalization test.
