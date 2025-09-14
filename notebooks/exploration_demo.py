# Simple exploration demo — run after training
import json
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base = Path(__file__).resolve().parents[1]
train_path = base / "data" / "invoices_train.jsonl"
df = pd.read_json(train_path, lines=True)

print("Dataset shape:", df.shape)
print(df.head())

# Plot monthly totals
df['date'] = pd.to_datetime(df['date'])
monthly = df.groupby(df['date'].dt.to_period('M'))['total'].sum().to_timestamp()

plt.figure()
monthly.plot(title="Monthly Invoice Totals")
plt.xlabel("Month")
plt.ylabel("Total")
plt.tight_layout()
plt.show()
