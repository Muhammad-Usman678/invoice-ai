# Invoice AI — End-to-End Modular Engine (MVP)

This repo contains a modular, explainable, and scalable **Invoice AI** pipeline that ingests raw/semi-structured invoices, extracts structured fields, classifies document type, detects anomalies/fraud, applies simple VAT rules, and exposes a **FastAPI** layer.

> ⚠️ **MVP Note:** This is a self-contained demonstration using synthetic data and minimal rules. It’s designed to be a strong starting point for real-world integration.

---

## Features
- **Synthetic Dataset Generator** (`synthetic_data.py`) with multilingual (EN/DE/AR) semi-structured invoice text.
- **ETL + Parsing** (`etl.py`) with locale-aware normalization.
- **SQLite Storage** (`storage.py`).
- **Type Classification** (`classifier.py`) using RandomForest + feature importances.
- **Anomaly/Fraud Detection** (`anomaly.py`) using IsolationForest + rule-based signals.
- **Language Detection** (`language.py`) simple rule-based detector.
- **Tax Classification** (`tax.py`) simple EU/GCC VAT rules for MVP.
- **Orchestration Pipeline** (`pipeline.py`) combining all modules.
- **API** (`api.py`) with `/upload`, `/predict`, `/summary` endpoints.
- **Training Script** (`scripts/train_models.py`) to generate data and train models.
- **Notebook**: see `notebooks` for examples (simple matplotlib demo in `exploration_demo.py`).

---

## Quickstart

```bash
# 1) Create & activate a virtualenv (recommended)
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# 2) Install requirements
pip install -r requirements.txt

# 3) Train models on synthetic data
python scripts/train_models.py

# 4) Run API
uvicorn invoice_ai.api:app --reload --port 8000
```

### Sample Requests
See `api_examples/` for ready-to-run `curl` commands.

---

## Project Structure

```
invoice_ai_project/
├── invoice_ai/
│   ├── __init__.py
│   ├── config.py
│   ├── storage.py
│   ├── synthetic_data.py
│   ├── language.py
│   ├── etl.py
│   ├── features.py
│   ├── classifier.py
│   ├── anomaly.py
│   ├── tax.py
│   └── pipeline.py
├── models/
│   ├── classifier.joblib
│   ├── tfidf.joblib
│   ├── column_transformer.joblib
│   └── anomaly_iforest.joblib
├── scripts/
│   └── train_models.py
├── data/
│   ├── invoices_train.jsonl
│   └── invoices_eval.jsonl
├── notebooks/
│   └── exploration_demo.py
├── api_examples/
│   ├── upload.json
│   └── curl_requests.sh
├── requirements.txt
└── README.md
```

---

## Notes on Explainability
- **Classifier**: Exposes `feature_importances_`. We also compute permutation importance during training in the script and save the top features.
- **Anomaly**: IsolationForest score + **transparent rule flags** (missing fields, duplicates, invalid VAT format, outliers per vendor) are combined into a normalized fraud score plus a list of human-readable reasons.

---

## Disclaimer
- VAT rules are **simplified**; for production, integrate a dedicated tax engine and consult local regulations.
- OCR is mocked by synthetic text. Replace the generator/ETL with your own OCR + parsing logic when integrating.
```

