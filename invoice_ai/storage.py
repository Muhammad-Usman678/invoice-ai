import sqlite3
import json
from typing import Dict, Any, List
from .config import DB_PATH

SCHEMA_SQL = '''
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id TEXT,
    vendor_name TEXT,
    vendor_tax_id TEXT,
    customer_tax_id TEXT,
    date TEXT,
    currency TEXT,
    total_amount REAL,
    num_items INTEGER,
    language TEXT,
    invoice_type TEXT,
    tax_status TEXT,
    fraud_score REAL,
    reasons TEXT,
    raw_text TEXT,
    structured_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
'''
def get_conn():
    conn = sqlite3.connect(str(DB_PATH))
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(SCHEMA_SQL)
    conn.commit()
    conn.close()

def insert_invoice(record: Dict[str, Any]) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        '''INSERT INTO invoices
        (invoice_id, vendor_name, vendor_tax_id, customer_tax_id, date, currency, total_amount, num_items,
         language, invoice_type, tax_status, fraud_score, reasons, raw_text, structured_json)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (
            record.get("invoice_id"),
            record.get("vendor_name"),
            record.get("vendor_tax_id"),
            record.get("customer_tax_id"),
            record.get("date"),
            record.get("currency"),
            record.get("total_amount"),
            record.get("num_items"),
            record.get("language"),
            record.get("invoice_type"),
            record.get("tax_status"),
            float(record.get("fraud_score", 0.0)),
            json.dumps(record.get("reasons", []), ensure_ascii=False),
            record.get("raw_text"),
            json.dumps(record, ensure_ascii=False),
        )
    )
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id

def fetch_recent(limit: int = 100) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, structured_json FROM invoices ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    results = []
    for _id, sjson in rows:
        try:
            results.append(json.loads(sjson))
        except Exception:
            pass
    return results
