import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Invoice AI Dashboard", layout="wide")

st.title("Invoice AI Dashboard")

# Connect to SQLite database
conn = sqlite3.connect("invoice_ai.sqlite")
df = pd.read_sql("SELECT * FROM invoices", conn)

if df.empty:
    st.warning("No invoices found. Upload some via the API first!")
    st.stop()

df['date'] = pd.to_datetime(df['date'], errors='coerce')

# Show recent invoices
st.subheader("Recent Invoices")
st.dataframe(df.tail(10))

# Monthly totals
st.subheader("Monthly Totals")
monthly = df.groupby(df['date'].dt.to_period('M'))['total_amount'].sum().to_timestamp()
st.bar_chart(monthly)

# Fraud score distribution
st.subheader("Fraud Score Distribution")
fig, ax = plt.subplots()
df['fraud_score'].plot(kind='hist', bins=10, ax=ax, color="skyblue", edgecolor="black")
ax.set_xlabel("Fraud Score")
ax.set_ylabel("Count")
st.pyplot(fig)


# ========================
# 🔍 SHAP Explainability (Single Invoice Only)
# ========================
import shap
import joblib
from invoice_ai.classifier import PREPROCESSOR_PATH, MODEL_PATH

st.subheader("🔍 SHAP Single-Invoice Explanation")

try:
    # Load artifacts
    pre = joblib.load(PREPROCESSOR_PATH)
    model = joblib.load(MODEL_PATH)

    # Expected feature set from training
    features_expected = ["vendor_name", "subtotal", "tax", "total", "num_items", "currency", "language"]

    # Start from DB copy
    X = df.copy()

    # Map DB -> training features
    X["total"] = X.get("total_amount", 0)
    for col in ["subtotal", "tax"]:
        if col not in X.columns:
            X[col] = 0
    for col in features_expected:
        if col not in X.columns:
            X[col] = 0

    # Final aligned dataframe
    X = X[features_expected].fillna(0)

    if X.empty:
        st.warning("No valid rows available for SHAP analysis.")
    else:
        sample = X.sample(min(50, len(X)), random_state=42)

        # Transform sample
        Xt = pre.transform(sample)
        if hasattr(Xt, "toarray"):
            Xt = Xt.toarray()

        # Get feature names from preprocessor
        feature_names = pre.get_feature_names_out()

        # Explain with SHAP
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(Xt)

        # --- Single-invoice explanation ---
        idx = st.number_input("Pick row index", 0, len(sample)-1, 0)
        st.write("Explaining row:", idx)

        row_data = Xt[idx]

        fig2, ax2 = plt.subplots()
        shap.waterfall_plot(
            shap.Explanation(
                values=shap_values[0][idx],
                base_values=explainer.expected_value[0],
                data=row_data,
                feature_names=feature_names
            ),
            max_display=15,
            show=False
        )
        st.pyplot(fig2)

except Exception as e:
    st.error(f"SHAP analysis failed: {e}")
