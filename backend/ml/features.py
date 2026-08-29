"""
Feature engineering for the Verityx risk model.

Scope: PaySim TRANSFER and CASH_OUT transactions only — these are the only
two transaction types in PaySim that ever carry isFraud = 1. PAYMENT,
CASH_IN, and DEBIT transactions are excluded from training entirely.

Every feature here is derived directly from fields that actually exist in
PaySim. We do NOT invent device, location, or velocity signals the dataset
cannot support — that kind of embellishment only exists in the demo seed
data used for the UI walkthrough (backend/seed_data.py), and must never be
confused with what this real model actually uses.
"""

import pandas as pd

FRAUD_ELIGIBLE_TYPES = ["TRANSFER", "CASH_OUT"]

FEATURE_COLUMNS = [
    "amount",
    "is_transfer",
    "orig_balance_error",
    "dest_balance_error",
    "orig_balance_wiped",
    "dest_balance_was_zero",
    "amount_to_orig_balance_ratio",
    "hour_of_day",
]


def filter_eligible_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only the transaction types that can ever be fraudulent in PaySim."""
    return df[df["type"].isin(FRAUD_ELIGIBLE_TYPES)].copy()


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Given a raw PaySim-shaped dataframe (already filtered to TRANSFER/CASH_OUT),
    return a new dataframe containing only the engineered feature columns
    defined in FEATURE_COLUMNS, in a fixed order.
    """
    out = pd.DataFrame(index=df.index)

    out["amount"] = df["amount"]

    out["is_transfer"] = (df["type"] == "TRANSFER").astype(int)

    # Balance-consistency signals: PaySim's known strongest fraud tell.
    # In a legitimate transfer, oldbalanceOrg - amount should equal
    # newbalanceOrig. Large deviation is suspicious.
    out["orig_balance_error"] = (
        df["oldbalanceOrg"] - df["amount"] - df["newbalanceOrig"]
    )
    out["dest_balance_error"] = (
        df["oldbalanceDest"] + df["amount"] - df["newbalanceDest"]
    )

    # Did the transaction drain the origin account to (near) zero?
    out["orig_balance_wiped"] = (
        (df["oldbalanceOrg"] > 0) & (df["newbalanceOrig"] == 0)
    ).astype(int)

    # Did the destination account start with a zero balance? A common
    # pattern for freshly-created mule accounts in this dataset.
    out["dest_balance_was_zero"] = (df["oldbalanceDest"] == 0).astype(int)

    # Amount relative to the sender's own starting balance.
    out["amount_to_orig_balance_ratio"] = df["amount"] / (df["oldbalanceOrg"] + 1)

    # step is hours since simulation start; convert to hour-of-day (0-23)
    out["hour_of_day"] = df["step"] % 24

    return out[FEATURE_COLUMNS]