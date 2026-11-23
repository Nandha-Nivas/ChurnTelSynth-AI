# ChurnTelSynth AI Demonstration Guide

## Start the website

1. Open PowerShell in the `ChurnTelSynth_AI` project folder.
2. Activate the environment and start the app:

   ```powershell
   .venv\Scripts\Activate.ps1
   python -m streamlit run app.py
   ```

3. Open the local address printed by Streamlit (usually `http://localhost:8501`).
4. Keep the terminal open while presenting.

## Explain the Home page

Introduce this as a college project about synthetic telecom-like data and churn estimates. Point to the customer counts, original held-out accuracy read from the saved metrics, CTGAN model availability, features, and technologies. Emphasize that the original records were simulated, not collected from telecom subscribers.

## Generate synthetic data

1. Open **Synthetic Data Generator**.
2. Choose a row count between 10 and 10,000. Good short demo sizes are 10, 100, or 500.
3. Click **Generate Synthetic Data** and wait for the success message.
4. Show the Yes/No counts and table preview. Explain that validation checks IDs, ranges, categories, and missing values.
5. Click **Download generated data as CSV** to save the preview. This page keeps the sample in memory and does not replace the saved synthetic dataset.

Generation requires the saved CTGAN model and dependencies to load. If organizational device policy blocks them, do not disable security controls; present the already saved dataset instead.

## Demonstrate churn prediction

1. Open **Churn Prediction**.
2. Enter or keep the example customer features. The form constrains numeric fields to the project ranges.
3. Click **Predict Customer Churn**.
4. Explain the Yes/No estimate, probability, and progress bar as model outputs, not certainty or advice.

## Explain analytics charts

Open **Analytics Dashboard**. Show the dataset, plan, network, churn, and age filters. The customer behavior and service quality tabs show churn, usage, recharge, complaints, and network charts. The comparison tab compares original simulated and synthetic records; the feature importance tab shows model associations, not causes. Use **Reset filters** if a selection leaves no rows.

## Explain model evaluation

Open **Model Evaluation**. The page shows numeric KS statistics, categorical TVD values, correlation heatmaps, churn rates, saved classifier metrics, and validation checks. Smaller KS/TVD values indicate closer measurements for these files only; they do not prove real-world realism. Correlations describe linear relationships. The synthetic classifier results are exploratory and not independent because CTGAN trained on the full original dataset.

## Download datasets and reports

- From **Dataset Explorer**, select Original or Synthetic, apply optional filters, then choose **Download Dataset as CSV**.
- From **Synthetic Data Generator**, download the current preview without overwriting the saved CSV.
- From **Model Evaluation**, choose **Download Evaluation Report** for the JSON report.

## Explain limitations

The source data is simulated. Generation clips out-of-range values, and the pre-clipping records or current correction logs are unavailable. The Step 5 category mappings combine Basic/Standard as Prepaid and map Fair to Average. Synthetic model results are lower than the original held-out metrics and are exploratory, not evidence of independent real-world performance.

## Stop the website

Return to the terminal running Streamlit and press **Ctrl+C**.
