# NEXUS AI — AIOps Incident Intelligence

NEXUS AI is an educational AIOps prototype for exploring system-metric anomaly detection, incident classification, log analysis, incident correlation, and evidence-assisted investigation.

## Current capabilities

- Isolation Forest anomaly detection over CPU, memory, API latency, and error-rate metrics
- Incident severity and risk scoring workflows
- Log analysis and incident-correlation outputs
- FastAPI endpoints for metrics, anomalies, summaries, and incident evidence
- Streamlit dashboard for exploring generated results
- Optional local Ollama-powered incident investigation using retrieved evidence
- Docker Compose services for the API, dashboard, metric generator, detector, and alert engine

This repository is a prototype, not a production autonomous remediation system. The copilot provides investigation suggestions; it must not execute infrastructure changes.

## Repository layout

```text
NEXUS-AI/
├── api/                 # FastAPI application
├── dashboard/           # Streamlit interface
├── data/
│   ├── raw/              # Input sample data
│   └── processed/        # Derived analysis outputs
├── models/               # Saved model artifacts
├── src/                  # Detection, correlation, alerts and copilot modules
├── tests/                # API and module tests
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Run locally

Use Python 3.11 or newer.

```bash
git clone https://github.com/sharau09/NEXUS-AI.git
cd NEXUS-AI
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Rebuild the sample analysis outputs

From the repository root, run the modules in this order:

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

These commands regenerate synthetic/demo telemetry and derived CSV outputs. They do not connect to a real production monitoring system.

Start the API:

```bash
uvicorn api.main:app --reload
```

Open the API docs at http://127.0.0.1:8000/docs.

In a second terminal, start the dashboard:

```bash
streamlit run dashboard/app.py
```

## Optional local LLM

The incident copilot uses Ollama and the `llama3.2:3b` model. Install Ollama separately, pull the model, and ensure its local service is running:

```bash
ollama pull llama3.2:3b
```

The API and dashboard can still be explored without using the LLM-backed investigation path.

## Docker

```bash
docker compose up --build
```

- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

The compose configuration expects the repository root as the build context. The Ollama service is not bundled in the containers; for LLM investigations, run Ollama on the host, pull `llama3.2:3b`, and ensure the host service is reachable from Docker.

## Tests

```bash
pytest -q
```

## Data and model notes

The committed CSV files and model artifact are sample project assets. Review `data/raw`, `data/processed`, and `models` before retraining. Generated or environment-specific outputs should not be treated as production monitoring data.

## Safety and limitations

- This is a demonstration project using sample/synthetic telemetry.
- Anomaly scores are not proof of a real service incident.
- Risk categories and root-cause labels require validation against representative operational data.
- The LLM copilot is advisory only. Do not connect it to write-enabled infrastructure tools without authentication, authorization, approval gates, audit logging, and rollback controls.

## Author

**Sharau Jagtap** · [GitHub](https://github.com/sharau09)
