"""Service for loading synthetic demonstration examples."""

from pathlib import Path
from typing import Dict, List

from app.core.exceptions import ResourceNotFoundError


EXAMPLES_DIR = Path(__file__).resolve().parents[3] / "examples"

_EXAMPLE_METADATA: List[Dict[str, str]] = [
    {
        "id": "payment_service",
        "title": "Payment Service",
        "filename": "payment_service.py",
        "description": (
            "Simulates payment processing with fee calculation, transaction storage, "
            "and refunds. Demonstrates currency precision, idempotency, and error handling checks."
        ),
        "business_requirements": (
            "1. Payment amount must be strictly positive (> 0) and not exceed 50,000.00 per transaction.\n"
            "2. Each transaction_id must be processed at most once (idempotency).\n"
            "3. Valid status transitions: PENDING -> AUTHORIZED -> CAPTURED (or FAILED/CANCELLED).\n"
            "4. Currency calculations must avoid floating-point rounding drift.\n"
            "5. Failed transactions must record a clear reason without swallowing errors silently."
        ),
    },
    {
        "id": "wallet_service",
        "title": "Wallet Management Service",
        "filename": "wallet_service.py",
        "description": (
            "Manages digital wallet balances, deposits, withdrawals, and transfers. "
            "Demonstrates balance invariants, atomic transfers, and daily limit validations."
        ),
        "business_requirements": (
            "1. Wallet balance must never become negative.\n"
            "2. Deposits and withdrawals must validate positive amounts with 2-decimal precision.\n"
            "3. Transfers between wallets must be atomic: debit and credit must both succeed or roll back.\n"
            "4. Self-transfers (same source and destination wallet) must be rejected.\n"
            "5. Daily withdrawal limit is 10,000.00 per wallet."
        ),
    },
    {
        "id": "interest_calculator",
        "title": "Interest Calculator",
        "filename": "interest_calculator.py",
        "description": (
            "Calculates simple and compound interest for savings and loan accounts. "
            "Demonstrates boundary condition handling, division-by-zero risks, and monetary rounding."
        ),
        "business_requirements": (
            "1. Principal must be greater than 0.\n"
            "2. Annual interest rate must be between 0% and 100% (0.0 to 1.0 inclusive).\n"
            "3. Time period in years and compounding frequency must be positive values.\n"
            "4. Monetary outputs should be rounded half-even to 2 decimal places.\n"
            "5. Negative inputs must raise a ValueError with a descriptive message."
        ),
    },
]


def list_examples() -> List[Dict[str, str]]:
    """Return all available demonstration examples with their source code."""
    results: List[Dict[str, str]] = []
    for meta in _EXAMPLE_METADATA:
        file_path = EXAMPLES_DIR / meta["filename"]
        source_code = file_path.read_text(encoding="utf-8") if file_path.exists() else ""
        results.append({**meta, "source_code": source_code})
    return results


def get_example(example_id: str) -> Dict[str, str]:
    """Return a single demonstration example by ID."""
    for item in list_examples():
        if item["id"] == example_id:
            return item
    raise ResourceNotFoundError(f"Example '{example_id}' not found.")
