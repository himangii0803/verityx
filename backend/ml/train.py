"""
Trains the Verityx risk model on PaySim data using a strict time-based
split to avoid data leakage: the model never sees transactions from a
later time step during training than it will be tested on. This mirrors
how the model would actually be deployed (predicting the future, not the
past) and is more honest than a random shuffle-split for time-series data.

Run from the backend/ directory with the virtualenv active:
    python -m ml.train
"""

import json
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from ml.features import engineer_features, filter_eligible_transactions, FEATURE_COLUMNS

DATA_PATH = "ml/data/paysim.csv"
MODEL_PATH = "ml/artifacts/risk_model.joblib"
METADATA_PATH = "ml/artifacts/model_metadata.json"

# Time-based split boundaries, expressed as fractions of the 744 total steps.
TRAIN_FRACTION = 0.70
VAL_FRACTION = 0.15
# Remaining ~0.15 is the held-out test set, used only in Stage 9.


def load_and_prepare():
    print("Loading raw PaySim data...")
    raw = pd.read_csv(DATA_PATH)

    eligible = filter_eligible_transactions(raw)
    print(f"Total rows: {len(raw):,} | TRANSFER/CASH_OUT rows: {len(eligible):,}")

    max_step = eligible["step"].max()
    train_cutoff = int(max_step * TRAIN_FRACTION)
    val_cutoff = int(max_step * (TRAIN_FRACTION + VAL_FRACTION))

    train_df = eligible[eligible["step"] <= train_cutoff]
    val_df = eligible[(eligible["step"] > train_cutoff) & (eligible["step"] <= val_cutoff)]
    test_df = eligible[eligible["step"] > val_cutoff]

    print(f"Train rows: {len(train_df):,} (steps 0-{train_cutoff})")
    print(f"Val rows:   {len(val_df):,} (steps {train_cutoff+1}-{val_cutoff})")
    print(f"Test rows:  {len(test_df):,} (steps {val_cutoff+1}-{max_step}) [held out, unused until Stage 9]")

    return train_df, val_df, test_df


def main():
    train_df, val_df, _test_df = load_and_prepare()

    X_train = engineer_features(train_df)
    y_train = train_df["isFraud"]

    X_val = engineer_features(val_df)
    y_val = val_df["isFraud"]

    print(f"\nTraining fraud rate: {y_train.mean():.4%}")
    print(f"Validation fraud rate: {y_val.mean():.4%}")

    print("\nTraining RandomForestClassifier (class_weight='balanced' to handle imbalance)...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        class_weight="balanced",
        n_jobs=-1,
        random_state=42,
    )
    model.fit(X_train, y_train)

    # Quick sanity check on validation set — NOT the formal evaluation.
    # Stage 9 builds the full precision/recall/confusion-matrix report
    # against the untouched held-out test set.
    val_score = model.score(X_val, y_val)
    print(f"\nQuick validation accuracy (sanity check only, not the real metric): {val_score:.4f}")

    joblib.dump(model, MODEL_PATH)
    print(f"\nModel saved to {MODEL_PATH}")

    metadata = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": "PaySim (synthetic, ealaxi/paysim1 on Kaggle)",
        "transaction_types_included": ["TRANSFER", "CASH_OUT"],
        "feature_columns": FEATURE_COLUMNS,
        "train_rows": len(X_train),
        "val_rows": len(X_val),
        "model_type": "RandomForestClassifier",
    }
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Metadata saved to {METADATA_PATH}")


if __name__ == "__main__":
    main()