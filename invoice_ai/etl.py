import re
from typing import Dict, Any, Tuple, List
from datetime import datetime
from dateutil import parser as dateparser

from .language import detect_language

DATE_PATTERNS = [
    r"(\d{4}-\d{2}-\d{2})",        # 2025-09-14
    r"(\d{2}[./-]\d{2}[./-]\d{4})" # 14.09.2025 or 09/14/2025
]

CURRENCY_SYMBOLS = {
    "€": "EUR",
    "$": "USD",
    "SAR": "SAR",
    "AED": "AED",
    "QAR": "QAR",
    "EUR": "EUR",
    "USD": "USD"
}

def _find(pattern: str, text: str) -> str:
    m = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    return m.group(1).strip() if m else ""

def normalize_date(s: str, lang: str) -> str:
    if not s:
        return ""
    try:
        # In DE, default to day-first
        if lang == "de":
            dt = dateparser.parse(s, dayfirst=True)
        else:
            dt = dateparser.parse(s)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return ""

def parse(text_or_json: Any) -> Dict[str, Any]:
    """Parse raw invoice text OR already structured JSON."""
    if isinstance(text_or_json, dict):
        data = text_or_json.copy()
        lang = data.get("language") or detect_language(data.get("raw_text", ""))[0]
        return {
            **data,
            "language": lang,
            "date": normalize_date(data.get("date", ""), lang),
            "currency": _normalize_currency(data.get("currency", "")),
            "num_items": len(data.get("items", [])),
        }

    raw = str(text_or_json)
    lang, _ = detect_language(raw)

    # Extract fields via regex heuristics
    invoice_id = _find(r"(?:Invoice\s*No|Rechnungsnummer|رقم\s*الفاتورة)[:\s]*([A-Za-z0-9-]+)", raw)
    if not invoice_id:
        invoice_id = _find(r"INV-([A-Z0-9]+)", raw)

    vendor_name = _find(r"(?:Vendor|Lieferant|البائع)[:\s]*(.*)", raw)
    vendor_tax = _find(r"(?:VAT\s*ID|USt-IdNr|الرقم\s*الضريبي)[:\s]*([A-Za-z0-9-]+)", raw)
    customer_tax = _find(r"(?:Customer\s*VAT|Kunde\s*USt-Id|ضريبة\s*العميل)[:\s]*([A-Za-z0-9-]+)", raw)

    # Date
    date = ""
    for pat in DATE_PATTERNS:
        candidate = _find(pat, raw)
        if candidate:
            date = normalize_date(candidate, lang)
            break

    # Currency
    currency = _find(r"(?:Currency|Währung|العملة)[:\s]*([A-Z€$]{3}|EUR|USD|SAR|AED|QAR|€|\$)", raw)
    currency = _normalize_currency(currency)

    # Totals
    def _num(s):
        try:
            return float(s.replace(",", "").replace("€", "").replace("$", ""))
        except:
            try:
                # German decimal comma
                return float(s.replace(".", "").replace(",", "."))
            except:
                return 0.0

    subtotal = _num(_find(r"(?:Subtotal|Zwischensumme|الإجمالي قبل الضريبة)[:\s]*([0-9.,€$]+)", raw))
    tax = _num(_find(r"(?:Tax|MwSt|الضريبة)[:\s]*([0-9.,€$]+)", raw))
    total = _num(_find(r"(?:Total|Gesamtsumme|الإجمالي)[:\s]*([0-9.,€$]+)", raw))

    # Count items
    num_items = len(re.findall(r"-(?:\s*Description|Artikel|الوصف).*", raw))

    return {
        "invoice_id": invoice_id or "",
        "vendor_name": vendor_name or "",
        "vendor_tax_id": vendor_tax or "",
        "customer_tax_id": customer_tax or "",
        "date": date or "",
        "currency": currency or "",
        "subtotal": subtotal,
        "tax": tax,
        "total": total if total > 0 else round(subtotal + tax, 2),
        "num_items": num_items,
        "language": lang,
        "raw_text": raw,
        "items": []  # omitted in text parse for brevity
    }

def _normalize_currency(cur: str) -> str:
    cur = (cur or "").strip()
    if not cur:
        return "EUR"
    if cur in CURRENCY_SYMBOLS:
        return CURRENCY_SYMBOLS[cur]
    return cur.upper()
