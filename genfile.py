from docx import Document

# Create document
doc = Document()
doc.add_heading("Invoice AI — Project Report", 0)

# Overview
doc.add_heading("Overview", level=1)
doc.add_paragraph(
    "Invoice AI is a modular machine learning pipeline that ingests raw invoice data, "
    "extracts structured fields, classifies invoice type, detects anomalies/fraud, "
    "and generates tax-compliant outputs. The system is explainable (via SHAP), "
    "scalable, and provides both an API layer and a Streamlit dashboard."
)

# Objectives
doc.add_heading("Objectives", level=1)
objectives = [
    "Automate invoice data extraction and normalization",
    "Classify invoices into categories (service, product, recurring, medical)",
    "Detect fraudulent or anomalous invoices using unsupervised learning",
    "Handle multilingual invoices with localization support",
    "Generate structured, tax-compliant outputs",
    "Provide explainability with SHAP",
    "Expose REST API and interactive dashboard"
]
for obj in objectives:
    doc.add_paragraph(obj, style="List Bullet")

# Architecture
doc.add_heading("System Architecture", level=1)
doc.add_paragraph("1. Dataset Simulation — Synthetic invoices with vendor/tax IDs, totals, currencies, items, and multiple languages")
doc.add_paragraph("2. ETL & Preprocessing — JSON/text parsing, normalization, storage in SQLite")
doc.add_paragraph("3. Invoice Classification — RandomForest on vendor, totals, items, currency, language; SHAP explainability")
doc.add_paragraph("4. Anomaly Detection — Isolation Forest for unusual totals, duplicates, missing fields")
doc.add_paragraph("5. Tax Classification — Rule-based VAT classification (standard, exempt, zero-rated)")
doc.add_paragraph("6. API Layer — FastAPI endpoints: /upload, /predict, /summary")
doc.add_paragraph("7. Dashboard — Streamlit for visualizations and SHAP explanations")

# Workflow
doc.add_heading("Workflow", level=1)
workflow_steps = [
    "Train models with `python -m scripts.train_models`",
    "Run API: `uvicorn invoice_ai.api:app --reload --port 8000`",
    "Test invoice upload via curl or Swagger UI",
    "Run dashboard: `streamlit run dashboard.py`"
]
for step in workflow_steps:
    doc.add_paragraph(step, style="List Number")

# Sample Output
doc.add_heading("Sample Output", level=1)
doc.add_paragraph(
    """{
  "extracted_fields": {"invoice_id": "INV-TEST12345", "vendor_name": "Acme Corp", "currency": "EUR", "total": 1799.98},
  "type_classification": {"type": "service", "confidence": 0.75},
  "fraud": {"score": 0.3, "reasons": ["duplicate_vendor_invoice_id"]},
  "tax_classification": "standard",
  "language": "en"
}"""
)

# Features
doc.add_heading("Key Features", level=1)
features = [
    "Synthetic dataset generation",
    "SQLite storage and querying",
    "RandomForest classification with SHAP explainability",
    "Isolation Forest anomaly detection",
    "Tax classification rules",
    "FastAPI REST API",
    "Streamlit dashboard"
]
for f in features:
    doc.add_paragraph(f, style="List Bullet")

# Future Improvements
doc.add_heading("Future Improvements", level=1)
improvements = [
    "Integrate OCR for scanned invoices",
    "Deploy dashboard on Streamlit Cloud or Hugging Face Spaces",
    "Use XGBoost/LightGBM for faster inference",
    "Add multilingual NLP embeddings",
    "Integrate with ERP/accounting software"
]
for imp in improvements:
    doc.add_paragraph(imp, style="List Bullet")

# Project Structure
doc.add_heading("Project Structure", level=1)
doc.add_paragraph(
    "invoice_ai_project/\n"
    "│── invoice_ai/ (core modules: api, pipeline, classifier, anomaly, features)\n"
    "│── scripts/train_models.py\n"
    "│── models/ (saved joblib models)\n"
    "│── data/ (synthetic dataset)\n"
    "│── invoice_ai.sqlite (database)\n"
    "│── dashboard.py (Streamlit app)\n"
    "│── api_examples/ (sample API requests)"
)

# Conclusion
doc.add_heading("Conclusion", level=1)
doc.add_paragraph(
    "This project demonstrates a real-world AI system for invoice processing: "
    "from ingestion to anomaly detection and reporting. With explainable ML via SHAP, "
    "modular design, and API/dashboard interfaces, Invoice AI can integrate into enterprise "
    "workflows to reduce manual effort, flag suspicious invoices, and ensure tax compliance."
)

# Save document
doc.save("Invoice_AI_Project_Report.docx")
print("Report saved as Invoice_AI_Project_Report.docx")
