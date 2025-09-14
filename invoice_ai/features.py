from typing import List, Dict, Any, Tuple
import pandas as pd

TEXT_COLS = ["vendor_name"]
NUM_COLS = ["subtotal", "tax", "total", "num_items"]
CAT_COLS = ["currency", "language"]

TARGET_COL = "invoice_type"

def to_dataframe(records: List[Dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(records)
    # Ensure important cols exist
    for c in TEXT_COLS + NUM_COLS + CAT_COLS + ["invoice_id", "vendor_tax_id", "customer_tax_id", "date"]:
        if c not in df.columns:
            df[c] = None
    return df

def feature_summary(df: pd.DataFrame) -> pd.DataFrame:
    return df[NUM_COLS].describe()
