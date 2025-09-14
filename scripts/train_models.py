import json
from pathlib import Path
from invoice_ai.synthetic_data import generate_dataset
from invoice_ai.etl import parse
from invoice_ai.classifier import train, PREPROCESSOR_PATH, MODEL_PATH, CLASSIFIER_PIPE_PATH
from invoice_ai.anomaly import train_iforest
from invoice_ai.storage import init_db
from invoice_ai.config import DATA_DIR

def main():
    ds = generate_dataset(n=800, eval_split=0.2)
    train_path = DATA_DIR / "invoices_train.jsonl"
    eval_path = DATA_DIR / "invoices_eval.jsonl"
    train_path.write_text(ds['train'], encoding="utf-8")
    eval_path.write_text(ds['eval'], encoding="utf-8")

    # Parse train records
    train_records = [parse(json.loads(line)) for line in train_path.read_text().splitlines()]
    raw_records = [json.loads(line) for line in train_path.read_text().splitlines()]
    for rec, raw in zip(train_records, raw_records):
        rec['invoice_type'] = raw['invoice_type']
        rec['vendor_country'] = raw.get('vendor_country')

    print("Training classifier on", len(train_records), "records")
    report = train(train_records)
    print("Classifier report:", report)

    print("Training anomaly IsolationForest")
    train_iforest(train_records)

    init_db()
    print("Done. Artifacts saved in models/:")
    print(f" - {PREPROCESSOR_PATH}")
    print(f" - {MODEL_PATH}")
    print(f" - {CLASSIFIER_PIPE_PATH}")

if __name__ == "__main__":
    main()
