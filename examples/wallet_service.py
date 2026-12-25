"""Synthetic Digital Wallet Management Service example for InvariantX v1.0.

Description:
Manages user wallet balances, deposits, withdrawals, and transfers.
Contains intentional edge-case and defensive coding issues for review.

Documented Business Rules:
1. Wallet balance must never become negative.
2. Deposits and withdrawals must validate positive amounts with 2-decimal precision.
3. Transfers between wallets must be atomic: debit and credit must both succeed or roll back.
4. Self-transfers (same source and destination wallet) must be rejected.
5. Daily withdrawal limit is 10,000.00 per wallet.

Example Inputs:
- wallet.deposit("user_1", 500.00)
- wallet.transfer("user_1", "user_2", 150.00)
"""

from typing import Dict


class WalletService:
    def __init__(self) -> None:
        self.balances: Dict[str, float] = {}

    def create_wallet(self, user_id: str, initial_balance: float = 0.0) -> float:
        self.balances[user_id] = initial_balance
        return self.balances[user_id]

    def deposit(self, user_id: str, amount: float) -> float:
        if user_id not in self.balances:
            self.balances[user_id] = 0.0
        # Potential issue: no check for amount <= 0 or NaN/inf
        self.balances[user_id] += amount
        return self.balances[user_id]

    def withdraw(self, user_id: str, amount: float) -> bool:
        if user_id not in self.balances:
            return False
        # Potential issue: no daily limit check and float comparison
        if self.balances[user_id] >= amount:
            self.balances[user_id] -= amount
            return True
        return False

    def transfer(self, from_user: str, to_user: str, amount: float) -> bool:
        # Potential issue: allows self-transfer and lacks atomic rollback if credit fails
        if self.withdraw(from_user, amount):
            self.deposit(to_user, amount)
            return True
        return False
