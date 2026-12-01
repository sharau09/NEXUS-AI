"""Lightweight TF-IDF retrieval over generated NEXUS incident evidence.

Files are read at query time rather than during module import so the API and
dashboard can start even before every analysis output has been generated.
"""
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = BASE_DIR / "data" / "processed"

SOURCE_FILES = (
    "anomaly_results.csv",
    "log_analysis_results.csv",
    "incident_correlation_results.csv",
)


def _documents_from_frame(frame: pd.DataFrame, label: str):
    documents = []
    for record in frame.fillna("").to_dict(orient="records"):
        parts = [f"{key}: {value}" for key, value in record.items() if str(value).strip()]
        if parts:
            documents.append(f"{label}. " + ". ".join(parts))
    return documents


def load_documents():
    documents = []
    missing = []
    for filename in SOURCE_FILES:
        path = PROCESSED_DIR / filename
        if not path.is_file():
            missing.append(filename)
            continue
        frame = pd.read_csv(path)
        documents.extend(_documents_from_frame(frame, filename.removesuffix(".csv")))
    if not documents:
        raise FileNotFoundError(
            "No incident evidence is available. Generate the processed analysis CSV files first."
        )
    return documents, missing


def search_incidents(question: str, top_k: int = 5):
    """Return relevant evidence with similarity scores for a natural-language query."""
    question = str(question).strip()
    if not question:
        return []
    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    documents, missing = load_documents()
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    document_vectors = vectorizer.fit_transform(documents)
    query_vector = vectorizer.transform([question])
    scores = cosine_similarity(query_vector, document_vectors).ravel()

    indices = scores.argsort()[::-1][:top_k]
    results = [
        {
            "document": documents[index],
            "similarity_score": round(float(scores[index]), 4),
        }
        for index in indices
        if scores[index] > 0
    ]
    return results
