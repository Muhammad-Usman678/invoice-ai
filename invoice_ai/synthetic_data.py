
import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json

TYPES = ["product", "service", "medical", "recurring"]

VENDORS = [
    ("Acme Corp", "DE123456789", "DE"),
    ("Müller GmbH", "DE987654321", "DE"),
    ("GlobalMed AG", "DE111222333", "DE"),
    ("Desert Solutions LLC", "AE100123456700003", "AE"),
    ("Doha Tech WLL", "QA123456789", "QA"),
    ("Riyadh Services", "SA1234567890", "SA"),
]

CUSTOMER_TAX_IDS = [
    "DE555444333", "FR12345678901", "GB999999973", "AE100123456700009", "SA9876543210", ""
]

CURRENCIES = ["EUR", "USD", "AED", "SAR", "QAR"]

EN_ITEMS = [
    ("Laptop", 899.99), ("Consulting Service", 1200.0), ("MRI Scan", 240.0),
    ("Cloud Subscription (Monthly)", 49.0), ("Office Chair", 149.99), ("Antibiotics", 35.0)
]
DE_ITEMS = [
    ("Laptop", 899.99), ("Beratungsleistung", 1200.0), ("Röntgen-Untersuchung", 120.0),
    ("Cloud-Abonnement (Monatlich)", 49.0), ("Bürostuhl", 149.99), ("Antibiotika", 29.0)
]
AR_ITEMS = [
    ("حاسوب محمول", 3200.0), ("خدمة استشارية", 4500.0), ("فحص أشعة", 900.0),
    ("اشتراك سحابي (شهري)", 180.0), ("كرسي مكتب", 550.0), ("مضادات حيوية", 120.0)
]

def random_date(days_back: int = 365) -> str:
    base = datetime.now() - timedelta(days=random.randint(0, days_back))
    return base.strftime("%Y-%m-%d")

def _safe_choice(seq, fallback=None):
    if seq:
        return random.choice(seq)
    return fallback if fallback is not None else None

def make_invoice(i: int) -> Dict[str, Any]:
    vendor_name, vendor_tax, vendor_country = random.choice(VENDORS)
    cust_tax = random.choice(CUSTOMER_TAX_IDS)
    currency = random.choice(CURRENCIES)
    inv_type = random.choice(TYPES)
    inv_id = f"INV-{uuid.uuid4().hex[:8].upper()}"
    date = random_date()

    # Language by vendor country heuristic
    if vendor_country == "DE":
        lang = "de"
        items_pool = DE_ITEMS
    elif vendor_country in ("AE", "QA", "SA"):
        lang = random.choice(["ar", "en"])
        items_pool = AR_ITEMS if lang == "ar" else EN_ITEMS
    else:
        lang = "en"
        items_pool = EN_ITEMS

    # Items based on type with safe fallbacks
    if inv_type == "product":
        forbidden = {"Consulting Service", "Beratungsleistung", "خدمة استشارية",
                     "Cloud Subscription (Monthly)", "Cloud-Abonnement (Monatlich)", "اشتراك سحابي (شهري)"}
        candidates = [it for it in items_pool if it[0] not in forbidden]
        if len(candidates) < 2:
            candidates = items_pool
        items = random.sample(candidates, k=min(2, len(candidates))) or [items_pool[0]]
    elif inv_type == "service":
        candidates = [it for it in items_pool if (
            "Consult" in it[0] or "Beratung" in it[0] or "Beratungsleistung" in it[0] or "استشار" in it[0]
        )]
        items = [_safe_choice(candidates, fallback=items_pool[0])]
    elif inv_type == "medical":
        candidates = [it for it in items_pool if (
            "Scan" in it[0] or "Röntgen" in it[0] or "Antibiot" in it[0] or "أشعة" in it[0] or "مضادات" in it[0]
        )]
        items = [_safe_choice(candidates, fallback=items_pool[-1])]
    else:  # recurring
        candidates = [it for it in items_pool if (
            "Cloud" in it[0] or "Cloud-Abonnement" in it[0] or "سحابي" in it[0]
        )]
        items = [_safe_choice(candidates, fallback=items_pool[0])]

    qtys = [random.randint(1, 5) for _ in items]
    lines = []
    total = 0.0
    for (name, price), qty in zip(items, qtys):
        line_total = round(price * qty, 2)
        lines.append({"description": name, "qty": qty, "unit_price": price, "line_total": line_total})
        total += line_total

    # Random VAT 0% for medical or cross-border
    vat_rate = 0.0 if inv_type in ("medical",) else random.choice([0.0, 0.05, 0.19])
    vat_amount = round(total * vat_rate, 2)
    grand_total = round(total + vat_amount, 2)

    # Semi-structured text (mock OCR output)
    if lang == "de":
        text = f"""Rechnung
Lieferant: {vendor_name}
USt-IdNr: {vendor_tax}
Kunde USt-Id: {cust_tax}
Datum: {date}
Währung: {currency}
Positionen:
"""
        for ln in lines:
            text += f"- Artikel: {ln['description']} | Anzahl: {ln['qty']} | Preis: {ln['unit_price']} | Betrag: {ln['line_total']}\\n"
        text += f"Zwischensumme: {total}\\nMwSt: {vat_amount}\\nGesamtsumme: {grand_total}\\nRechnungsnummer: {inv_id}\\n"
    elif lang == "ar":
        text = f"""فاتورة
البائع: {vendor_name}
الرقم الضريبي: {vendor_tax}
ضريبة العميل: {cust_tax}
التاريخ: {date}
العملة: {currency}
بنود:
"""
        for ln in lines:
            text += f"- الوصف: {ln['description']} | الكمية: {ln['qty']} | السعر: {ln['unit_price']} | المجموع: {ln['line_total']}\\n"
        text += f"الإجمالي قبل الضريبة: {total}\\nالضريبة: {vat_amount}\\nالإجمالي: {grand_total}\\nرقم الفاتورة: {inv_id}\\n"
    else:
        text = f"""Invoice
Vendor: {vendor_name}
VAT ID: {vendor_tax}
Customer VAT: {cust_tax}
Date: {date}
Currency: {currency}
Items:
"""
        for ln in lines:
            text += f"- Description: {ln['description']} | Qty: {ln['qty']} | Price: {ln['unit_price']} | Amount: {ln['line_total']}\\n"
        text += f"Subtotal: {total}\\nTax: {vat_amount}\\nTotal: {grand_total}\\nInvoice No: {inv_id}\\n"

    json_struct = {
        "invoice_id": inv_id,
        "vendor_name": vendor_name,
        "vendor_tax_id": vendor_tax,
        "customer_tax_id": cust_tax,
        "date": date,
        "currency": currency,
        "items": lines,
        "subtotal": total,
        "tax": vat_amount,
        "total": grand_total,
        "language": lang,
        "invoice_type": inv_type,
        "vendor_country": vendor_country,
        "raw_text": text
    }
    return json_struct

def generate_dataset(n: int = 600, eval_split: float = 0.15) -> Dict[str, str]:
    data = [make_invoice(i) for i in range(n)]
    cut = int(n * (1 - eval_split))
    train = data[:cut]
    evald = data[cut:]
    return {
        "train": "\n".join(json.dumps(d, ensure_ascii=False) for d in train),
        "eval": "\n".join(json.dumps(d, ensure_ascii=False) for d in evald)
    }
