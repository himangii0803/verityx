"""
Evaluates the trained Verityx risk model against the held-out test set —
the portion of PaySim data with the latest time steps, which train.py
never showed the model. This is the only place "official" performance
numbers come from. Nothing in the UI is allowed to show numbers that
didn't come out of this script.

Run from the backend/ directory with the virtualenv active:
    python -m ml.evaluate
"""

import json
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

from ml.features import engineer_features, filter_eligible_transactions
from ml.train import DATA_PATH, MODEL_PATH, TRAIN_FRACTION, VAL_FRACTION

METRICS_PATH = "ml/artifacts/evaluation_metrics.json"

# The decision threshold: model outputs a fraud probability 0-1; anything
# at or above this becomes a "flag as risky" prediction. This is a
# deliberately chosen, clearly-labeled operating point — not something
# baked silently into the model.
DECISION_THRESHOLD = 0.5


def main():
    print("Loading raw PaySim data...")
    raw = pd.read_csv(DATA_PATH)
    eligible = filter_eligible_transactions(raw)

    max_step = eligible["step"].max()
    train_cutoff = int(max_step * TRAIN_FRACTION)
    val_cutoff = int(max_step * (TRAIN_FRACTION + VAL_FRACTION))

    test_df = eligible[eligible["step"] > val_cutoff]
    print(f"Held-out test rows: {len(test_df):,} (steps {val_cutoff+1}-{max_step})")
    print("This data was NOT used in training or validation (Stage 8).")

    X_test = engineer_features(test_df)
    y_test = test_df["isFraud"]

    print(f"Test set fraud rate: {y_test.mean():.4%}")

    model = joblib.load(MODEL_PATH)

    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= DECISION_THRESHOLD).astype(int)

    precision = precision_score(y_test, predictions, zero_division=0)
    recall = recall_score(y_test, predictions, zero_division=0)
    f1 = f1_score(y_test, predictions, zero_division=0)

    tn, fp, fn, tp = confusion_matrix(y_test, predictions).ravel()

    print("\n--- Held-out test set results ---")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1:        {f1:.4f}")
    print(f"Confusion matrix -> TP: {tp}  FP: {fp}  TN: {tn}  FN: {fn}")

    # Sanity-check note printed to the console — precision/recall on a
    # ~0.3% positive-rate dataset is genuinely a hard problem; we do not
    # want to be surprised by a low precision number, we want to report
    # it honestly and let the cost framework (Stage 10) put it in context.

    results = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": "PaySim (synthetic, ealaxi/paysim1 on Kaggle) — held-out test split",
        "test_rows": int(len(test_df)),
        "test_fraud_rate": float(y_test.mean()),
        "decision_threshold": DECISION_THRESHOLD,
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "confusion_matrix": {
            "true_positive": int(tp),
            "false_positive": int(fp),
            "true_negative": int(tn),
            "false_negative": int(fn),
        },
    }

    with open(METRICS_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nMetrics saved to {METRICS_PATH}")


if __name__ == "__main__":
    main()