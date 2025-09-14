from typing import Dict, Any, List
from .etl import parse
from .language import detect_language
from .anomaly import score as anomaly_score, load_iforest
from .tax import classify_vat
from .storage import init_db, insert_invoice
from .classifier import predict as clf_predict, load_pipeline_or_none as load_clf

def process_invoice(raw: Any) -> Dict[str, Any]:
    # Parse
    parsed = parse(raw)

    # Language (reconfirm)
    lang, lang_conf = detect_language(parsed.get("raw_text",""))
    parsed["language"] = parsed.get("language") or lang
    parsed["language_confidence"] = lang_conf

    # Type classification
    clf = load_clf()
    if clf is not None:
        typed = clf_predict([parsed])[0]
    else:
        typed = parsed.copy()
        typed["invoice_type"] = typed.get("invoice_type", "unknown")
        typed["type_confidence"] = None
        typed["type_proba"] = None

    # Anomaly / Fraud
    anomaly = anomaly_score([typed])[0]

    # Tax classification
    tax_status = classify_vat({**anomaly})
    anomaly["tax_status"] = tax_status

    # Persist
    init_db()
    insert_invoice(anomaly)

    # Prepare structured output
    result = {
        "extracted_fields": {
            "invoice_id": anomaly.get("invoice_id"),
            "vendor_name": anomaly.get("vendor_name"),
            "vendor_tax_id": anomaly.get("vendor_tax_id"),
            "customer_tax_id": anomaly.get("customer_tax_id"),
            "date": anomaly.get("date"),
            "currency": anomaly.get("currency"),
            "subtotal": anomaly.get("subtotal"),
            "tax": anomaly.get("tax"),
            "total": anomaly.get("total"),
            "num_items": anomaly.get("num_items"),
            "language": anomaly.get("language"),
        },
        "language": anomaly.get("language"),
        "type_classification": {
            "type": anomaly.get("invoice_type"),
            "confidence": anomaly.get("type_confidence"),
            "proba": anomaly.get("type_proba"),
        },
        "fraud": {
            "score": anomaly.get("fraud_score"),
            "reasons": anomaly.get("reasons"),
        },
        "tax_classification": tax_status,
        "explanations": {
            "language_confidence": anomaly.get("language_confidence"),
        },
        "raw_text": anomaly.get("raw_text", "")
    }
    return result

def process_batch(records: List[Any]) -> List[Dict[str, Any]]:
    return [process_invoice(r) for r in records]
