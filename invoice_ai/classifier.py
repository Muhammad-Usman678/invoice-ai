from typing import List, Dict, Any
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.pipeline import Pipeline
from sklearn.inspection import permutation_importance
import joblib
import json

from .config import MODELS_DIR, RANDOM_STATE
from .features import NUM_COLS, CAT_COLS, TARGET_COL, to_dataframe

# Paths for saving models
PREPROCESSOR_PATH = MODELS_DIR / "preprocessor.joblib"
MODEL_PATH = MODELS_DIR / "rf_model.joblib"
CLASSIFIER_PIPE_PATH = MODELS_DIR / "classifier_pipeline.joblib"
PERMIMP_PATH = MODELS_DIR / "perm_importance.json"


def build_preprocessor() -> ColumnTransformer:
    """
    Build preprocessing transformer:
      - numeric columns passthrough
      - vendor_name, currency, language, and categorical cols as OneHot
    """
    return ColumnTransformer(
        transformers=[
            ("num", "passthrough", NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"),
             ["vendor_name", "currency", "language"] + CAT_COLS),
        ]
    )


def train(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Train RandomForest classifier and save preprocessor + model.
    """
    df = to_dataframe(records)
    df = df.dropna(subset=[TARGET_COL])

    # Build feature matrix (drop duplicates just in case)
    X = df[["vendor_name"] + NUM_COLS + CAT_COLS + ["currency", "language"]].copy()
    X = X.loc[:, ~X.columns.duplicated()]
    y = df[TARGET_COL]

    # Fit preprocessor
    pre = build_preprocessor()
    X_transformed = pre.fit_transform(X)

    # Train RF model
    clf = RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE,
        class_weight="balanced_subsample",
        n_jobs=-1
    )
    clf.fit(X_transformed, y)

    # Save artifacts
    joblib.dump(pre, PREPROCESSOR_PATH)
    joblib.dump(clf, MODEL_PATH)

    # Also save combined pipeline for API use
    pipe = Pipeline([("pre", pre), ("clf", clf)])
    joblib.dump(pipe, CLASSIFIER_PIPE_PATH)

    # Evaluate on training set
    preds = clf.predict(X_transformed)
    report = classification_report(y, preds, output_dict=True)

    # Permutation importance (on transformed features)
    try:
        rng = np.random.RandomState(RANDOM_STATE)
        r = permutation_importance(
            clf, X_transformed, y,
            n_repeats=10, random_state=rng, n_jobs=-1
        )
        top_idx = np.argsort(r.importances_mean)[::-1][:20].tolist()
        with open(PERMIMP_PATH, "w") as f:
            json.dump({
                "top_feature_indices": top_idx,
                "importances_mean": r.importances_mean[top_idx].tolist()
            }, f)
    except Exception:
        pass

    return {"report": report}


def load_pipeline_or_none():
    """Load full pipeline (preprocessor + classifier)."""
    if CLASSIFIER_PIPE_PATH.exists():
        return joblib.load(CLASSIFIER_PIPE_PATH)
    return None


def predict(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Predict invoice types for given records using the trained pipeline.
    """
    pipe = load_pipeline_or_none()
    if pipe is None:
        raise RuntimeError("Classifier not trained. Run scripts/train_models.py first.")

    df = to_dataframe(records)
    X = df[["vendor_name"] + NUM_COLS + CAT_COLS + ["currency", "language"]].copy()
    X = X.loc[:, ~X.columns.duplicated()]

    y_pred = pipe.predict(X)
    try:
        y_proba = pipe.predict_proba(X)
    except Exception:
        y_proba = None

    results = []
    for i, rec in enumerate(records):
        out = rec.copy()
        out["invoice_type"] = str(y_pred[i])
        if y_proba is not None and hasattr(pipe, "classes_"):
            classes = list(pipe.classes_)
            proba_dict = {str(classes[j]): float(y_proba[i][j]) for j in range(len(classes))}
            out["type_confidence"] = proba_dict.get(out["invoice_type"], None)
            out["type_proba"] = proba_dict
        results.append(out)
    return results
