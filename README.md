# ChurnTelSynth AI v2.0

**Scalable 3D Synthetic Telecom Usage Generator, Hybrid REST/AI API Suite & Churn Intelligence Platform**

## Overview

ChurnTelSynth AI v2.0 is an end-to-end generative AI and predictive analytics platform for the telecom domain. It overcomes static 5,000-row dataset limits by generating **10,000 to 50,000+ brand-new synthetic subscriber records** on demand using a trained CTGAN deep neural generator, a FastAPI REST microservice, live external public APIs (World Bank Telecom Indicators & RandomUser.me demographic telemetry), and plug-and-play AI/LLM scenario synthesis (Google Gemini, OpenAI, Groq, or Built-in Smart Engine).

## Key Features

- **10k–50k+ Brand-New Data Generation**: Chunked CTGAN neural sampling, Hybrid API + CTGAN scenario synthesis, and Ultra-Fast Parametric + Public API generation (never slicing static 5k CSVs).
- **FastAPI REST Microservice (`src/api_server.py`)**: Full OpenAPI/Swagger backend (`/api/v1/health`, `/api/v1/generate`, `/api/v1/predict`, `/api/v1/evaluate`, `/api/v1/ai-scenario`, `/api/v1/connections`, `/api/v1/external/telecom-metrics`).
- **Live External & AI API Integration (`src/api_integrations.py`)**:
  - Live **World Bank Open Data REST API** (India mobile cellular penetration telemetry)
  - Live **RandomUser.me Public REST API** (fresh demographic seed calibration)
  - Optional **Google Gemini / OpenAI / Groq API** integration for natural-language telecom scenarios & personalized customer retention playbooks (with built-in keyless Smart Engine fallback)
- **Futuristic Dark 3D WebGL UI (`app.py` + `src/ui_components.py`)**:
  - Interactive **Three.js 3D Telecom 5G Network Globe** with animated Bezier signal packets
  - 3D tilt-reactive holographic eSIM cards
  - 3D Neural Synthesis particle flow animation
  - Interactive **3D Plotly Subscriber Telemetry Clusters** and **3D Churn Risk Surface Topography**
- **Live Cohort Fidelity Evaluation**: Dynamically compute KS statistics, TVD, Pearson correlation differences, and churn group breakdowns on newly generated 10k–50k+ cohorts or the saved 5k benchmark report.
- **Publication-Grade Word Report (`ChurnTelSynth_AI_Project_Report.docx`)**: Rebuilt with formal cover page, executive callouts, architecture diagram, embedded evaluation figures, shaded tables, and running page numbers (`python -m src.build_report`).

## Quick Start

### 1. Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### 2. Start the FastAPI REST Backend (Optional — Embedded Mode Works Automatically)
```powershell
python -m uvicorn src.api_server:app --host 127.0.0.1 --port 8000
```
Open Swagger API docs at `http://127.0.0.1:8000/docs`.

### 3. Start the 3D Streamlit Web Studio
```powershell
python -m streamlit run app.py
```

### 4. Generate 10,000+ Records via CLI
```powershell
python -m src.synthetic_generator --rows 10000 --mode hybrid_api
```

### 5. Run Full Automated Test Suite
```powershell
python -m pytest -v
```
