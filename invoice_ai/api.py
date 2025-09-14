from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import Any, List, Dict
from .pipeline import process_invoice
from .storage import fetch_recent

app = FastAPI(title="Invoice AI API", version="0.1.0")

class InvoicePayload(BaseModel):
    content: Any

@app.post("/upload")
def upload_invoice(payload: InvoicePayload):
    result = process_invoice(payload.content)
    return result

@app.post("/predict")
def predict(payload: InvoicePayload):
    return process_invoice(payload.content)

@app.get("/summary")
def summary(limit: int = 50) -> List[Dict[str, Any]]:
    return fetch_recent(limit=limit)
