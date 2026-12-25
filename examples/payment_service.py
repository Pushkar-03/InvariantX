"""Synthetic Payment Processing Service example for InvariantX v1.0.

Description:
Simulates a payment processing workflow with transaction limits, status
transitions, and idempotency checks. Intentionally contains subtle code quality
and business logic issues (e.g., float arithmetic for currency, missing
idempotency enforcement, broad exception handling) for demonstration.

Documented Business Rules:
1. Payment amount must be strictly positive (> 0) and not exceed 50,000.00 per transaction.
2. Each transaction_id must be processed at most once (idempotency).
3. Valid status transitions: PENDING -> AUTHORIZED -> CAPTURED (or FAILED/CANCELLED).
4. Currency calculations must avoid floating-point rounding drift.
5. Failed transactions must record a clear reason without swallowing errors silently.

Example Inputs:
- process_payment("txn_001", 199.99, "USD") -> {"status": "CAPTURED", ...}
- process_payment("txn_001", 199.99, "USD") -> should reject duplicate transaction_id
"""

from typing import Dict, Any


class PaymentProcessor:
    def __init__(self):
        self.transactions: Dict[str, Dict[str, Any]] = {}
        self.max_limit = 50000.0

    def process_payment(self, transaction_id: str, amount: float, currency: str = "USD"):
        if amount <= 0:
            return {"status": "FAILED", "error": "Invalid amount"}

        # Potential issue: float arithmetic & missing upper limit check
        fee = amount * 0.029 + 0.30
        net_amount = amount - fee

        try:
            # Potential issue: overwrites existing transaction without idempotency check
            self.transactions[transaction_id] = {
                "amount": amount,
                "fee": fee,
                "net_amount": net_amount,
                "currency": currency,
                "status": "CAPTURED",
            }
            return self.transactions[transaction_id]
        except Exception:
            # Potential issue: bare/broad exception swallowing error details
            return {"status": "FAILED"}

    def refund_payment(self, transaction_id: str, refund_amount: float):
        tx = self.transactions.get(transaction_id)
        if not tx:
            return None
        # Potential issue: does not verify if status is CAPTURED or if refund_amount > tx["amount"]
        tx["status"] = "REFUNDED"
        tx["refunded_amount"] = refund_amount
        return tx
