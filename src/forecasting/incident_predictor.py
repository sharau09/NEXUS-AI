"""Train and evaluate an incident-risk classifier.

The saved model is fitted on all available labelled rows. Historical risk
scores are generated with out-of-fold probabilities so each row's score comes
from a model that did not train on that row.
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict,
    train_test_split,
)

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = BASE_DIR / "data" / "processed" / "anomaly_results.csv"
MODEL_PATH = BASE_DIR / "models" / "incident_prediction_model.pkl"
FEATURES = ["cpu_usage", "memory_usage", "api_latency", "error_rate"]
TARGET = "anomaly"


def build_model():
    return RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )


def get_risk_level(score):
    if score >= 70:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def train_and_score(data_path=DATA_PATH):
    df = pd.read_csv(data_path)
    missing = [column for column in FEATURES + [TARGET] if column not in df]
    if missing:
        raise ValueError(f"Training data is missing required columns: {missing}")
    df = df.dropna(subset=FEATURES + [TARGET]).copy()
    if df.empty or df[TARGET].nunique() != 2:
        raise ValueError("Training requires non-empty data containing both anomaly classes.")
    class_counts = df[TARGET].value_counts()
    folds = min(5, int(class_counts.min()))
    if folds < 2:
        raise ValueError("At least two rows per class are required for out-of-fold risk scoring.")

    X, y = df[FEATURES], df[TARGET].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    evaluation_model = build_model()
    evaluation_model.fit(X_train, y_train)
    predictions = evaluation_model.predict(X_test)
    probabilities = evaluation_model.predict_proba(X_test)[:, 1]
    print("Holdout model performance:")
    print(classification_report(y_test, predictions, zero_division=0))
    print(f"Holdout ROC-AUC: {roc_auc_score(y_test, probabilities):.4f}")

    # Generate honest historical risk scores without scoring on training rows.
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    out_of_fold = cross_val_predict(
        build_model(), X, y, cv=cv, method="predict_proba", n_jobs=1
    )[:, 1]

    # Fit the deployable artifact on all labelled records.
    final_model = build_model()
    final_model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_model, MODEL_PATH)

    df["incident_risk_score"] = (out_of_fold * 100).round(2)
    df["incident_risk"] = df["incident_risk_score"].map(get_risk_level)
    df.to_csv(data_path, index=False)
    print(f"Saved model to {MODEL_PATH}")
    print("Out-of-fold risk summary:")
    print(df["incident_risk"].value_counts())
    return df


if __name__ == "__main__":
    train_and_score()
