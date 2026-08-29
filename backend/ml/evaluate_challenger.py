"""
Evaluates the SAME trained model as evaluate.py, but at the Challenger
policy's classification threshold, on the identical held-out test set.
This isolates the effect of the threshold/policy choice from the model
itself — a fair, controlled comparison for Shadow Arena.

Run from the backend/ directory with the virtualenv active:
    python -m ml.evaluate_challenger
"""

import json
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

from ml.features import engineer_features, filter_eligible_transactions
from ml.train import DATA_PATH, MODEL_PATH, TRAIN_FRACTION, VAL_FRACTION
from costs import CHALLENGER_THRESHOLD

METRICS_PATH = "ml/artifacts/challenger_metrics.json"


def main():
    print("Loading raw PaySim data...")
    raw = pd.read_csv(DATA_PATH)
    eligible = filter_eligible_transactions(raw)

    max_step = eligible["step"].max()
    val_cutoff = int(max_step * (TRAIN_FRACTION + VAL_FRACTION))
    test_df = eligible[eligible["step"] > val_cutoff]

    X_test = engineer_features(test_df)
    y_test = test_df["isFraud"]

    model = joblib.load(MODEL_PATH)
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= CHALLENGER_THRESHOLD).astype(int)

    precision = precision_score(y_test, predictions, zero_division=0)
    recall = recall_score(y_test, predictions, zero_division=0)
    f1 = f1_score(y_test, predictions, zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_test, predictions).ravel()

    print(f"\n--- Challenger (threshold={CHALLENGER_THRESHOLD}) held-out results ---")
    print(f"Precision: {precision:.4f}  Recall: {recall:.4f}  F1: {f1:.4f}")
    print(f"TP: {tp}  FP: {fp}  TN: {tn}  FN: {fn}")

    results = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "policy": "challenger",
        "dataset": "PaySim (synthetic, ealaxi/paysim1 on Kaggle) — held-out test split",
        "test_rows": int(len(test_df)),
        "test_fraud_rate": float(y_test.mean()),
        "decision_threshold": CHALLENGER_THRESHOLD,
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "confusion_matrix": {
            "true_positive": int(tp), "false_positive": int(fp),
            "true_negative": int(tn), "false_negative": int(fn),
        },
    }
    with open(METRICS_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved to {METRICS_PATH}")


if __name__ == "__main__":
    main()