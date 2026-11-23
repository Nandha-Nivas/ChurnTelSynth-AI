# ChurnTelSynth AI

**Synthetic Telecom Usage & Churn Generator**

## Introduction

ChurnTelSynth AI is a college project that demonstrates synthetic tabular data generation and customer churn prediction. It creates telecom-like customer records with CTGAN, explores them with interactive charts, and estimates churn using a saved Random Forest pipeline.

## Problem statement

Telecom customer records can contain sensitive information, which makes sharing data for learning and experimentation difficult. This project demonstrates how a synthetic dataset can be used to explore workflows while keeping all records simulated. Synthetic records are not a replacement for real data or proof of real-world performance.

## Project objectives

- Generate a simulated 5,000-row telecom dataset.
- Clean the data and prepare categorical and numeric columns for CTGAN.
- Train and save a CTGAN model, then sample synthetic records.
- Train and save a churn classifier using simulated records.
- Explore datasets, predictions, and evaluation results through Streamlit.

## Technologies

Python, Streamlit, Pandas, NumPy, CTGAN, PyTorch, Scikit-learn, Plotly, SciPy, Matplotlib, Joblib, and pytest.

## Architecture

```text
app.py                         Streamlit website
src/data_generator.py          Simulated source data
src/data_preprocessing.py      Cleaning and CTGAN-ready data
src/schema.py                  Shared numeric feature ranges
src/ctgan_training.py          CTGAN training workflow (already completed)
src/synthetic_generator.py     Sampling and validating synthetic records
src/churn_prediction.py        Saved Random Forest workflow and prediction
src/analytics.py               Reusable interactive analytics charts
src/evaluation.py              Synthetic quality comparisons and JSON report
tests/test_project.py          Read-only automated checks
data/raw/                      Simulated source CSV
data/processed/                Cleaned and CTGAN-ready CSV files
data/synthetic/                Saved synthetic CSV
models/                        Saved models, metrics, and feature chart
reports/                       Evaluation and final test reports
docs/                          Demonstration guide and project summary
```

## Dataset description

The customer data has 13 columns: customer ID, age, gender, plan type, network quality, monthly recharge, internet usage in GB, call minutes, complaints, customer tenure, payment delay days, customer support calls, and churn (Yes/No). The original dataset was generated using Python simulation rules. It is not a real telecom dataset.

Files:

- `data/raw/telecom_customers.csv` — generated source records.
- `data/processed/telecom_cleaned.csv` — cleaned records with customer IDs.
- `data/processed/telecom_ctgan_ready.csv` — CTGAN input, excluding customer IDs.
- `data/synthetic/synthetic_customers.csv` — CTGAN sample output.

## CTGAN and synthetic data generation

CTGAN is a generative model for tabular data. It was trained on the prepared data and saved to `models/ctgan_model.pkl`. The generation page loads this saved model to sample new rows; opening the page does not train the model. Generation validates the 13-column schema, unique IDs, missing values, ranges, and allowed categories. Page previews remain in memory and can be downloaded without replacing the saved CSV.

The training labels Basic and Standard are combined as Prepaid, Premium becomes Postpaid, and Fair network quality becomes Average in the saved synthetic output. Synthetic numerical values are clipped to project ranges. These operations can change distributions and relationships.

## Churn prediction

`src/churn_prediction.py` trains a pipeline that handles categorical features and applies a Random Forest classifier. The saved pipeline is `models/churn_model.pkl`; its held-out metrics are in `models/churn_metrics.json`. The website loads the existing pipeline and accepts the 11 customer features (excluding ID and target). Numeric inputs are range-checked. The result is a model estimate, not a guarantee.

### Saved model performance

The values below are read from the existing metrics file, not hard-coded in the website.

| Metric | Original held-out test | Synthetic exploratory evaluation |
| --- | ---: | ---: |
| Accuracy | 0.8720 | 0.6596 |
| Precision | 0.7580 | 0.4610 |
| Recall | 0.8207 | 0.4009 |
| F1 score | 0.7881 | 0.4289 |

Original test ROC-AUC is **0.9432**. The synthetic evaluation is exploratory and is not an independent generalization test: CTGAN was trained on the full original dataset, including records later used in the Random Forest test split. The synthetic scores are lower than the original held-out scores.

## Website features

Start the app and use the sidebar to open:

- **Home** — dataset counts, saved original test accuracy, project overview, model, features, and tools.
- **Synthetic Data Generator** — sample rows from saved CTGAN, preview and download them.
- **Churn Prediction** — submit customer fields for a Yes/No estimate and probability.
- **Dataset Explorer** — filter and download either saved dataset.
- **Analytics Dashboard** — inspect behavior, usage, churn, service quality, and feature importance.
- **Model Evaluation** — compare numerical and categorical distributions, correlations, churn rates, model results, and validation checks; download the JSON report.

## Evaluation methodology

Run `python -m src.evaluation` to compare the saved original and synthetic CSVs. Customer IDs are excluded from statistics. Numerical fields are summarized by mean, median, standard deviation, minimum, and maximum. Two-sample Kolmogorov-Smirnov (KS) statistics compare empirical numeric distributions; smaller values generally indicate closer distributions for these files, but do not prove realism. Categorical proportions are compared with Total Variation Distance (TVD), where 0 means equal proportions and larger values mean more difference. Pearson correlation heatmaps and their average absolute off-diagonal difference compare linear relationships. The report also checks ranges, missing values, IDs, categories, churn, and saved prediction metrics.

Comparison copies use the documented category mappings (Basic/Standard to Prepaid, Premium to Postpaid; Fair to Average). The source CSVs stay unchanged. The current data shows average numerical KS **0.1932**, average categorical TVD **0.0869**, average absolute correlation difference **0.1263**, and an overall churn percentage-point difference of **2.88**. These statistics describe this dataset pair only; no combined scientific quality score is claimed.

The report is `reports/synthetic_quality_report.json`. Earlier generation clipped numeric values, but the pre-clipping records and current-run correction logs were not saved. Historical correction counts are therefore not treated as current measurements. Churn rates by plan, network, and complaint count are observed associations, not causal effects.

## Limitations

- The source customers are simulated, not real subscribers.
- CTGAN saw the full original dataset, including records used later in the classifier test split.
- Synthetic values were clipped to ranges; clipping may distort distributions.
- Category mappings merge Basic/Standard and Fair/Average labels for comparison.
- Synthetic churn metrics are exploratory and lower than the original test metrics; they do not establish independent real-world generalization.
- KS and TVD measure selected distribution differences; Pearson correlation covers linear relationships only.
- The environment used for project testing may block native CTGAN/PyTorch or scikit-learn components through organizational application control. Do not disable security controls; use an approved Python environment if blocked.

## Installation

Use Python 3.10 or newer. From this project directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If organizational device policy blocks a dependency or executable, use an approved environment or contact the organization’s support team. Do not disable the policy.

## Running instructions

Start the website:

```powershell
python -m streamlit run app.py
```

Generate a fresh dataset from the saved CTGAN model (this replaces the default generated CSV, so the app preview/download is safer for demonstrations):

```powershell
python -m src.synthetic_generator --rows 5000
```

Run evaluation and refresh its JSON report:

```powershell
python -m src.evaluation
```

Stop the website with **Ctrl+C** in the terminal that is running Streamlit.

## Testing

Install project dependencies including pytest, then run:

```powershell
python -m pytest
```

Tests read saved inputs, verify schemas/ranges/categories, exercise prediction with the saved pipeline, test evaluation/report consistency, and check analytics filtering. They do not retrain models or write to the source datasets. Full CTGAN sampling requires an environment where the saved model and CTGAN/PyTorch dependencies can load.

## Future improvements

- Train CTGAN without using the classifier’s held-out test records.
- Save pre-clipping outputs and per-run correction logs.
- Review category mappings with domain experts.
- Add privacy checks and more statistical utility measures.
- Evaluate on a genuinely independent, appropriately authorized dataset.
