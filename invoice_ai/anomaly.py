from typing import List, Dict, Any, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
from .config import MODELS_DIR, RANDOM_STATE

IFOREST_PATH = MODELS_DIR / "anomaly_iforest.joblib"

# Helper to scale to 0..1
def _minmax(x):
    x = np.asarray(x, dtype=float)
    if x.size == 0:
        return x
    mn, mx = np.nanmin(x), np.nanmax(x)
    if mx - mn < 1e-9:
        return np.zeros_like(x)
    return (x - mn) / (mx - mn)

def train_iforest(records: List[Dict[str, Any]]):
    df = pd.DataFrame(records)
    df["num_items"] = df.get("num_items", 0)
    X = df[["total", "num_items"]].fillna(0.0).astype(float).values
    clf = IsolationForest(random_state=RANDOM_STATE, n_estimators=200, contamination="auto")
    clf.fit(X)
    joblib.dump(clf, IFOREST_PATH)
    return {"status": "trained"}

def load_iforest():
    if IFOREST_PATH.exists():
        return joblib.load(IFOREST_PATH)
    return None

def _rule_flags(rec: Dict[str, Any], seen_pairs: set) -> Tuple[List[str], float]:
    reasons = []
    bonus = 0.0

    # Missing key fields
    for k in ["invoice_id", "vendor_name", "vendor_tax_id", "date", "currency", "total"]:
        if not rec.get(k):
            reasons.append(f"missing_{k}")
            bonus += 0.1

    # Duplicate (vendor, invoice_id)
    pair = (rec.get("vendor_name",""), rec.get("invoice_id",""))
    if pair in seen_pairs and all(pair):
        reasons.append("duplicate_vendor_invoice_id")
        bonus += 0.3

    # VAT format heuristic
    taxid = (rec.get("vendor_tax_id") or "")
    if taxid:
        # Simple sanity checks
        if not any(ch.isdigit() for ch in taxid):
            reasons.append("invalid_tax_id_format")
            bonus += 0.15
        if len(taxid) < 6:
            reasons.append("short_tax_id")
            bonus += 0.1

    # Weekend issue date (not necessarily fraud, but unusual)
    date = (rec.get("date") or "")
    try:
        import datetime as dt
        d = dt.datetime.strptime(date, "%Y-%m-%d")
        if d.weekday() >= 5:
            reasons.append("weekend_invoice_date")
            bonus += 0.05
    except Exception:
        pass

    return reasons, min(bonus, 0.6)

def score(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    for r in records:
        seen.add((r.get("vendor_name",""), r.get("invoice_id","")))

    df = pd.DataFrame(records)
    df["num_items"] = df.get("num_items", 0)
    X = df[["total", "num_items"]].fillna(0.0).astype(float).values

    clf = load_iforest()
    if clf is None:
        # train quickly on provided set as fallback
        clf = IsolationForest(random_state=RANDOM_STATE, n_estimators=200, contamination="auto")
        clf.fit(X)

    iso_raw = -clf.decision_function(X)  # higher means more anomalous
    iso_scaled = _minmax(iso_raw)

    out = []
    for i, rec in enumerate(records):
        reasons, bonus = _rule_flags(rec, seen_pairs=seen)
        fraud_score = float(min(1.0, iso_scaled[i] * 0.7 + bonus))
        r = rec.copy()
        r["fraud_score"] = fraud_score
        r["reasons"] = reasons
        out.append(r)
    return out
