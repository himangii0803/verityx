"""
Demo/seed data for local development and demonstrations.

IMPORTANT: This data is entirely synthetic and clearly labeled as such
wherever it is exposed via the API. It must never be confused with real
model evaluation results (see the Evaluation & Regret Lab, built later,
which uses actual held-out test metrics).
"""

from datetime import datetime, timedelta

now = datetime.utcnow()

DEMO_CASES = [
    {
        "id": "CASE-1001",
        "merchant": "Northwind Electronics",
        "amount": 42.50,
        "risk_level": "low",
        "risk_score": 0.08,
        "status": "approved",
        "created_at": (now - timedelta(hours=1)).isoformat(),
    },
    {
        "id": "CASE-1002",
        "merchant": "Aster & Vine Home Goods",
        "amount": 1875.00,
        "risk_level": "high",
        "risk_score": 0.91,
        "status": "needs_review",
        "created_at": (now - timedelta(hours=2)).isoformat(),
    },
    {
        "id": "CASE-1003",
        "merchant": "Continental Freight Supply",
        "amount": 640.20,
        "risk_level": "moderate",
        "risk_score": 0.54,
        "status": "needs_review",
        "created_at": (now - timedelta(hours=3)).isoformat(),
    },
    {
        "id": "CASE-1004",
        "merchant": "Palmer & Co. Bookshop",
        "amount": 19.99,
        "risk_level": "low",
        "risk_score": 0.03,
        "status": "approved",
        "created_at": (now - timedelta(hours=5)).isoformat(),
    },
    {
        "id": "CASE-1005",
        "merchant": "Meridian Travel Bookings",
        "amount": 2140.00,
        "risk_level": "high",
        "risk_score": 0.88,
        "status": "held",
        "created_at": (now - timedelta(hours=6)).isoformat(),
    },
]

# Transparent, labeled assumptions for the false-positive cost estimate shown
# on the dashboard. These are placeholder business assumptions — they will be
# formalized into the full cost framework in a later stage.
DEMO_COST_ASSUMPTIONS = {
    "manual_review_cost_usd": 4.50,
    "customer_friction_cost_usd": 2.00,
}
# Detailed per-case data, keyed by case ID. This powers the Risk Investigation
# screen: signals, and the three-category evidence used by the Why Not? Engine.
# All of this is structured, backend-owned data — never LLM-invented.
DEMO_CASE_DETAILS = {
    "CASE-1001": {
        "signals": [
            {"name": "Transaction amount", "detail": "$42.50 — within normal range for this account"},
            {"name": "Account age", "detail": "3 years, consistent activity"},
        ],
        "evidence_for_intervention": [],
        "evidence_against_intervention": [
            "Account has 3 years of consistent, low-risk transaction history",
            "Merchant category matches this account's typical spending pattern",
        ],
        "evidence_missing": [],
    },
    "CASE-1002": {
        "signals": [
            {"name": "Transaction amount", "detail": "$1,875.00 — 6.2x this account's 90-day average"},
            {"name": "Device", "detail": "First transaction from this device fingerprint"},
            {"name": "Velocity", "detail": "3rd transaction attempt within 40 minutes"},
        ],
        "evidence_for_intervention": [
            "Amount is a significant statistical outlier for this account",
            "New, previously unseen device",
            "Unusually high transaction velocity in a short window",
        ],
        "evidence_against_intervention": [
            "Shipping address matches the address on file for 14 months",
        ],
        "evidence_missing": [
            "No prior chargeback history available for this account (limited sample)",
            "Device geolocation could not be resolved",
        ],
    },
    "CASE-1003": {
        "signals": [
            {"name": "Transaction amount", "detail": "$640.20 — 2.1x this account's 90-day average"},
            {"name": "Location", "detail": "Billing and shipping country mismatch"},
        ],
        "evidence_for_intervention": [
            "Billing/shipping country mismatch",
            "Amount above typical range for this account",
        ],
        "evidence_against_intervention": [
            "Account has completed 11 prior international purchases without incident",
            "Device matches a previously trusted device",
        ],
        "evidence_missing": [
            "Merchant-side confirmation of shipping method not yet available",
        ],
    },
    "CASE-1004": {
        "signals": [
            {"name": "Transaction amount", "detail": "$19.99 — routine, low-value purchase"},
        ],
        "evidence_for_intervention": [],
        "evidence_against_intervention": [
            "Small amount, well within normal account behavior",
            "Long-standing account with no prior flags",
        ],
        "evidence_missing": [],
    },
    "CASE-1005": {
        "signals": [
            {"name": "Transaction amount", "detail": "$2,140.00 — 8.7x this account's 90-day average"},
            {"name": "Device", "detail": "New device, new IP range"},
            {"name": "Account activity", "detail": "Password reset 22 minutes before this transaction"},
        ],
        "evidence_for_intervention": [
            "Very large deviation from typical spend",
            "New device and new IP range together",
            "Password reset immediately preceding the transaction — a known account-takeover pattern",
        ],
        "evidence_against_intervention": [
            "Account holder has an active support ticket mentioning a recent phone upgrade, which is consistent with a new device",
        ],
        "evidence_missing": [
            "Two-factor authentication status at time of password reset is not available in this dataset",
        ],
    },
}


# Entity relationship data for the investigation graph. Relationships are
# derived from shared identifiers across the demo case set (same account,
# same merchant, same device-like signal) — not randomly generated.
DEMO_ENTITY_GRAPHS = {
    "CASE-1002": {
        "nodes": [
            {"id": "CASE-1002", "type": "case", "label": "CASE-1002"},
            {"id": "ACC-central-8841", "type": "account", "label": "Account •8841"},
            {"id": "MERCH-aster-vine", "type": "merchant", "label": "Aster & Vine Home Goods"},
            {"id": "DEV-fp-2210", "type": "device", "label": "Device fp-2210"},
            {"id": "CASE-1003", "type": "case", "label": "CASE-1003"},
        ],
        "edges": [
            {"source": "CASE-1002", "target": "ACC-central-8841", "relationship": "originated by", "strength": "strong"},
            {"source": "CASE-1002", "target": "MERCH-aster-vine", "relationship": "sent to", "strength": "strong"},
            {"source": "CASE-1002", "target": "DEV-fp-2210", "relationship": "first seen on", "strength": "weak"},
            {"source": "DEV-fp-2210", "target": "CASE-1003", "relationship": "also used in", "strength": "weak"},
        ],
    },
    "CASE-1003": {
        "nodes": [
            {"id": "CASE-1003", "type": "case", "label": "CASE-1003"},
            {"id": "ACC-central-5502", "type": "account", "label": "Account •5502"},
            {"id": "MERCH-continental", "type": "merchant", "label": "Continental Freight Supply"},
            {"id": "DEV-fp-2210", "type": "device", "label": "Device fp-2210"},
            {"id": "CASE-1002", "type": "case", "label": "CASE-1002"},
        ],
        "edges": [
            {"source": "CASE-1003", "target": "ACC-central-5502", "relationship": "originated by", "strength": "strong"},
            {"source": "CASE-1003", "target": "MERCH-continental", "relationship": "sent to", "strength": "strong"},
            {"source": "CASE-1003", "target": "DEV-fp-2210", "relationship": "shared device with", "strength": "weak"},
            {"source": "DEV-fp-2210", "target": "CASE-1002", "relationship": "also used in", "strength": "weak"},
        ],
    },
    "CASE-1005": {
        "nodes": [
            {"id": "CASE-1005", "type": "case", "label": "CASE-1005"},
            {"id": "ACC-central-9971", "type": "account", "label": "Account •9971"},
            {"id": "MERCH-meridian", "type": "merchant", "label": "Meridian Travel Bookings"},
            {"id": "DEV-fp-7734", "type": "device", "label": "Device fp-7734 (new)"},
        ],
        "edges": [
            {"source": "CASE-1005", "target": "ACC-central-9971", "relationship": "originated by", "strength": "strong"},
            {"source": "CASE-1005", "target": "MERCH-meridian", "relationship": "sent to", "strength": "strong"},
            {"source": "CASE-1005", "target": "DEV-fp-7734", "relationship": "first seen on", "strength": "weak"},
        ],
    },
}