# Project Summary: ChurnTelSynth AI

## Project name

**ChurnTelSynth AI – Synthetic Telecom Usage & Churn Generator**

## Problem statement

Customer data can be sensitive and difficult to share. A learning project can use simulated and synthetic records to demonstrate data preparation, generation, analytics, and churn prediction without presenting them as real customer records.

## Proposed solution

The project builds a simulated telecom dataset, prepares it for CTGAN, generates new synthetic rows, applies a saved Random Forest model for churn estimates, and presents these workflows through a Streamlit website.

## Technologies

Python, Streamlit, Pandas, NumPy, CTGAN, PyTorch, Scikit-learn, Plotly, SciPy, Matplotlib, Joblib, and pytest.

## Architecture

- `src/data_generator.py` creates simulated source records.
- `src/data_preprocessing.py` cleans records and creates the CTGAN-ready data.
- `src/schema.py` defines numeric ranges shared by preprocessing, generation, prediction, evaluation, and the website form.
- `src/ctgan_training.py` trains and saves the tabular generator.
- `src/synthetic_generator.py` samples records and validates their output.
- `src/churn_prediction.py` trains the Random Forest pipeline and provides prediction helpers.
- `src/analytics.py` builds reusable dashboard charts and filters.
- `src/evaluation.py` compares saved original and synthetic data and writes a JSON report.
- `app.py` presents six pages: Home, Synthetic Data Generator, Churn Prediction, Dataset Explorer, Analytics Dashboard, and Model Evaluation.

## Main features

- Synthetic row previews and CSV downloads.
- Customer churn label and probability estimates.
- Dataset browsing, filtering, and downloads.
- Interactive usage, recharge, service, and churn charts.
- Numeric, categorical, correlation, and classifier evaluation.
- Automated checks for saved datasets and reports.

## Results

Both original and saved synthetic datasets contain 5,000 records. The original held-out metrics are accuracy 0.8720, precision 0.7580, recall 0.8207, F1 0.7881, and ROC-AUC 0.9432. The exploratory synthetic evaluation reports accuracy 0.6596, precision 0.4610, recall 0.4009, and F1 0.4289. The synthetic churn percentage is 31.88%, compared with 29.00% for the original data. Average numerical KS is 0.1932, average categorical TVD is 0.0869, and the average absolute correlation difference is 0.1263.

The JSON evaluation report is saved at `reports/synthetic_quality_report.json`.

## Advantages

- Demonstrates a complete tabular data workflow with reusable modules.
- Provides an interactive interface suitable for classroom demonstrations.
- Keeps generated previews downloadable without overwriting the saved synthetic dataset.
- Reports both metrics and limitations instead of presenting a single quality score.

## Limitations

- Original customers are simulated, not real telecom subscribers.
- CTGAN trained on all original records, including records later used in the Random Forest test split, so synthetic evaluation is not independent.
- Numerical clipping may change distributions; pre-clipping data and run-specific correction logs were not retained.
- Plan and network labels were mapped for comparisons, which loses detail.
- Synthetic prediction metrics are lower and do not establish real-world generalization.
- KS/TVD describe selected distributions, while Pearson correlation captures linear relationships only.

## Future scope

Use a properly separated CTGAN training dataset, retain pre-clipping data and correction logs, assess privacy risks, explore additional utility measures, and validate only with an appropriately authorized independent dataset.

## Conclusion

ChurnTelSynth AI demonstrates how synthetic records can support learning and interactive analysis. The saved results show measurable differences between the source and generated data, so outputs should be treated as educational examples rather than validated real-world telecom data.
