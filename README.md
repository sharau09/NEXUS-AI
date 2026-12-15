# NEXUS AI — AIOps Incident Intelligence

[![CI](https://github.com/sharau09/NEXUS-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/sharau09/NEXUS-AI/actions/workflows/tests.yml)

NEXUS AI is an AIOps prototype for turning system telemetry and application logs into a more structured incident-investigation workflow. It combines anomaly detection, incident classification, log analysis and evidence-assisted investigation behind an API and dashboard.

## What it explores
- Isolation Forest anomaly detection over CPU, memory, API latency and error-rate metrics.
- Incident severity and risk-scoring workflows.
- Log parsing, analysis and incident correlation.
- FastAPI endpoints for metrics, anomalies, summaries and incident evidence.
- Streamlit dashboard for exploring generated telemetry and results.
- Optional local Ollama-powered investigation using retrieved evidence.
- Docker Compose services for the API, dashboard and supporting demo processes.

## Architecture
```text
Synthetic / sample telemetry + logs
                |
       Feature preparation
                |
      Anomaly and incident analysis
                |
       Correlation + evidence
                |
        FastAPI service
                |
       Streamlit dashboard
                |
       Optional local LLM
```

## Run locally
Use Python 3.11 or newer:
```bash
git clone https://github.com/sharau09/NEXUS-AI.git
cd NEXUS-AI
python -m venv .venv
```
Activate the environment and install dependencies:
```bash
pip install -r requirements.txt
```
Regenerate demo artifacts from the repository root:
```bash
python -m src.data_generator.generate_data
python -m src.anomaly_detection.anomaly_model
python -m src.incident_classification.severity_engine
python -m src.root_cause.root_cause_engine
python -m src.log_intelligence.generate_logs
python -m src.log_intelligence.log_analyzer
python -m src.forecasting.incident_predictor
python -m src.incident_correlation.correlation_engine
```
Start the API:
```bash
uvicorn api.main:app --reload
```
In another terminal, launch the dashboard:
```bash
streamlit run dashboard/app.py
```
API docs: http://127.0.0.1:8000/docs.

## Optional local LLM
The investigation copilot uses Ollama with `llama3.2:3b`. Install Ollama separately, pull the model with `ollama pull llama3.2:3b`, and ensure the local service is reachable. Core API/dashboard exploration does not require the LLM path.

## Docker
```bash
docker compose up --build
```
The compose configuration exposes the API on port 8000 and dashboard on port 8501. Ollama is not bundled; configure host connectivity separately if using the optional local model.

## Tech
Python · FastAPI · Streamlit · scikit-learn · Pandas · Docker Compose · Ollama

## Safety and limitations
This is a demonstration using sample/synthetic telemetry, not a production monitoring or autonomous remediation platform. Anomaly scores do not prove an incident, and root-cause suggestions require validation against real operational evidence. The LLM copilot is advisory only; do not connect it to write-enabled infrastructure tools without strong authentication, authorization, human approval, audit logs and rollback controls.

## Author
**Sharau Jagtap** · [GitHub](https://github.com/sharau09)
