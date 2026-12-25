"""Unit tests for the synthetic financial demonstration examples."""

from examples.interest_calculator import calculate_compound_interest, calculate_simple_interest
from examples.payment_service import PaymentProcessor
from examples.wallet_service import WalletService


def test_payment_processor_basic():
    processor = PaymentProcessor()
    result = processor.process_payment("txn_001", 100.0, "USD")
    assert result["status"] == "CAPTURED"
    assert result["amount"] == 100.0


def test_wallet_service_transfer():
    wallet = WalletService()
    wallet.create_wallet("alice", 500.0)
    wallet.create_wallet("bob", 100.0)
    assert wallet.transfer("alice", "bob", 150.0) is True
    assert wallet.balances["alice"] == 350.0
    assert wallet.balances["bob"] == 250.0


def test_interest_calculators():
    simple = calculate_simple_interest(1000, 0.05, 2)
    assert simple == 1100.0
    compound = calculate_compound_interest(10000, 0.05, 3, 12)
    assert compound == 11614.72
