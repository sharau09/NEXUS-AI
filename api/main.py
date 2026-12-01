"""FastAPI endpoints for the NEXUS AI incident-intelligence prototype."""
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"

app = FastAPI(
    title="NEXUS AI",
    description="AIOps incident intelligence and evidence-assisted investigation.",
    version="1.1.0",
)


def load_results(filename: str) -> pd.DataFrame:
    path = PROCESSED_DIR / filename
    if not path.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Required analysis file is missing: {filename}. Run the data pipeline first.",
        )
    try:
        return pd.read_csv(path)
    except (OSError, pd.errors.ParserError) as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to read analysis file: {filename}.",
        ) from exc


@app.get("/")
def home():
    return {"message": "NEXUS AI is running", "docs": "/docs"}


@app.get("/health")
def health_check():
    required = [
        "anomaly_results.csv",
        "incident_correlation_results.csv",
        "log_analysis_results.csv",
    ]
    missing = [name for name in required if not (PROCESSED_DIR / name).is_file()]
    return {
        "status": "ok" if not missing else "degraded",
        "missing_analysis_files": missing,
    }


@app.get("/metrics")
def get_metrics(limit: int = Query(default=20, ge=1, le=500)):
    df = load_results("anomaly_results.csv")
    return df.head(limit).to_dict(orient="records")


@app.get("/anomalies")
def get_anomalies(limit: int = Query(default=100, ge=1, le=1000)):
    df = load_results("anomaly_results.csv")
    if "anomaly" not in df:
        raise HTTPException(status_code=503, detail="Anomaly output is missing the anomaly column.")
    return df.loc[df["anomaly"] == 1].head(limit).to_dict(orient="records")


@app.get("/summary")
def get_summary():
    df = load_results("anomaly_results.csv")
    if "anomaly" not in df:
        raise HTTPException(status_code=503, detail="Anomaly output is missing the anomaly column.")
    total = len(df)
    anomaly_count = int(df["anomaly"].fillna(0).sum())
    return {
        "total_records": total,
        "normal_records": total - anomaly_count,
        "anomalies_detected": anomaly_count,
        "anomaly_percentage": round(anomaly_count / total * 100, 2) if total else 0.0,
    }


@app.get("/incidents")
def get_incidents(limit: int = Query(default=100, ge=1, le=1000)):
    return get_anomalies(limit)


@app.get("/severity-summary")
def severity_summary():
    df = load_results("anomaly_results.csv")
    if "severity" not in df:
        raise HTTPException(status_code=503, detail="Anomaly output is missing the severity column.")
    return df["severity"].value_counts(dropna=False).to_dict()


@app.get("/root-causes")
def get_root_causes(limit: int = Query(default=100, ge=1, le=1000)):
    df = load_results("anomaly_results.csv")
    columns = [
        "timestamp", "cpu_usage", "memory_usage", "api_latency",
        "error_rate", "severity", "root_cause",
    ]
    missing = [column for column in columns if column not in df]
    if missing:
        raise HTTPException(status_code=503, detail=f"Missing root-cause columns: {missing}")
    return df.loc[df["anomaly"] == 1, columns].head(limit).to_dict(orient="records")


@app.get("/root-cause-summary")
def root_cause_summary():
    df = load_results("anomaly_results.csv")
    if not {"anomaly", "root_cause"}.issubset(df.columns):
        raise HTTPException(status_code=503, detail="Root-cause analysis columns are unavailable.")
    return df.loc[df["anomaly"] == 1, "root_cause"].value_counts(dropna=False).to_dict()


@app.get("/incident-risk-summary")
def incident_risk_summary():
    df = load_results("anomaly_results.csv")
    if "incident_risk" not in df:
        raise HTTPException(status_code=503, detail="Incident-risk output is unavailable.")
    return df["incident_risk"].value_counts(dropna=False).to_dict()


@app.get("/high-risk-incidents")
def high_risk_incidents(limit: int = Query(default=100, ge=1, le=1000)):
    df = load_results("anomaly_results.csv")
    if "incident_risk" not in df:
        raise HTTPException(status_code=503, detail="Incident-risk output is unavailable.")
    return df.loc[df["incident_risk"] == "HIGH"].head(limit).to_dict(orient="records")


@app.get("/incident-correlations")
def get_incident_correlations(limit: int = Query(default=100, ge=1, le=1000)):
    return load_results("incident_correlation_results.csv").head(limit).to_dict(orient="records")


@app.get("/correlation-summary")
def correlation_summary():
    df = load_results("incident_correlation_results.csv")
    if "related_log_count" not in df:
        raise HTTPException(status_code=503, detail="Correlation output is missing related_log_count.")
    count = len(df)
    return {
        "total_correlated_incidents": count,
        "total_related_logs": int(df["related_log_count"].fillna(0).sum()),
        "average_related_logs": round(float(df["related_log_count"].mean()), 2) if count else 0.0,
    }


@app.get("/copilot")
def incident_copilot(question: str = Query(min_length=3, max_length=1000)):
    try:
        from src.incident_copilot.copilot_engine import search_incidents
        results = search_incidents(question)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail="Incident evidence files are unavailable.") from exc
    return {"question": question, "relevant_evidence": results}
