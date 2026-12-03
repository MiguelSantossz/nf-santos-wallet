from decimal import Decimal
import pytest

from models.transaction_type import TransactionType
from models.wallet import Wallet


def test_create_wallet_default_values():
    wallet = Wallet("freec")

    assert wallet.user_id == "freec"
    assert wallet.balance == Decimal("0.00")
    assert wallet.transactions == ()
    assert wallet.positions == {}


@pytest.mark.parametrize(
    ("invalid_user_id", "expected_error"),
    [
        (125, TypeError),
        (True, TypeError),
        (None, TypeError),
        ("", ValueError),
        ("     ", ValueError),
    ],
)
def test_wallet_rejects_invalid_user_id(invalid_user_id, expected_error):
    with pytest.raises(expected_error):
        Wallet(invalid_user_id)


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("10", Decimal("10.00")),
        ("10.5", Decimal("10.50")),
        ("250.75", Decimal("250.75")),
        (" 02.5 ", Decimal("2.50")),
    ],
)
def test_validate_value_accepts_valid_strings(raw_value, expected):
    assert Wallet.validate_value(raw_value) == expected


@pytest.mark.parametrize(
    ("raw_value", "expected_error"),
    [
        ("-5", ValueError),
        ("0.142", ValueError),
        (120, TypeError),
        (True, TypeError),
        ("", ValueError),
        ("0", ValueError),
        ("abcd", ValueError),
        ("   ", ValueError),
    ],
)
def test_validate_value_rejects_invalid_values(raw_value, expected_error):
    with pytest.raises(expected_error):
        Wallet.validate_value(raw_value)


def test_deposit_valid_value_updates_balance_and_records_transaction():
    wallet = Wallet("freec")
    wallet.deposit("100.00")
    wallet.deposit("50.00")

    assert wallet.balance == Decimal("150.00")
    assert len(wallet.transactions) == 2

    tx1, tx2 = wallet.transactions
    assert tx1.tx_type == TransactionType.DEPOSIT
    assert tx1.total == Decimal("100.00")
    assert tx1.balance_after == Decimal("100.00")

    assert tx2.tx_type == TransactionType.DEPOSIT
    assert tx2.total == Decimal("50.00")
    assert tx2.balance_after == Decimal("150.00")


@pytest.mark.parametrize(
    ("raw_value", "expected_error"),
    [
        (10, TypeError),
        ("", ValueError),
        (True, TypeError),
        ("abcd", ValueError),
    ],
)
def test_deposit_rejects_invalid_values(raw_value, expected_error):
    wallet = Wallet("freec")
    with pytest.raises(expected_error):
        wallet.deposit(raw_value)

    assert wallet.balance == Decimal("0.00")
    assert wallet.transactions == ()


def test_withdraw_valid_amount_updates_balance_and_records_transaction():
    wallet = Wallet("freec")
    wallet.deposit("100.00")
    wallet.withdraw("50.00")
    wallet.withdraw("25.00")

    assert wallet.balance == Decimal("25.00")
    assert len(wallet.transactions) == 3

    tx_withdraw_1 = wallet.transactions[1]
    assert tx_withdraw_1.tx_type == TransactionType.WITHDRAW
    assert tx_withdraw_1.total == Decimal("50.00")
    assert tx_withdraw_1.balance_after == Decimal("50.00")


@pytest.mark.parametrize(
    ("raw_value", "expected_error"),
    [
        ("104s", ValueError),
        (100.00, TypeError),
        ("Banana", ValueError),
        ("-5.00", ValueError),
        (True, TypeError),
    ],
)
def test_withdraw_rejects_invalid_values(raw_value, expected_error):
    wallet = Wallet("freec")
    with pytest.raises(expected_error):
        wallet.withdraw(raw_value)

    assert wallet.balance == Decimal("0.00")


def test_withdraw_insufficient_funds():
    wallet = Wallet("freec")
    wallet.deposit("100.00")

    with pytest.raises(ValueError):
        wallet.withdraw("200.00")

    assert wallet.balance == Decimal("100.00")
    assert len(wallet.transactions) == 1


def test_transfer_to_updates_both_wallets_and_transactions():
    sender = Wallet("u_alice")
    receiver = Wallet("u_bob")
    sender.deposit("200.00")

    sender.transfer_to(receiver, "75.50")

    assert sender.balance == Decimal("124.50")
    assert receiver.balance == Decimal("75.50")

    sender_tx = sender.transactions[-1]
    receiver_tx = receiver.transactions[-1]

    assert sender_tx.tx_type == TransactionType.TRANSFER_OUT
    assert sender_tx.total == Decimal("75.50")
    assert sender_tx.balance_after == Decimal("124.50")
    assert sender_tx.counterparty == "u_bob"

    assert receiver_tx.tx_type == TransactionType.TRANSFER_IN
    assert receiver_tx.total == Decimal("75.50")
    assert receiver_tx.balance_after == Decimal("75.50")
    assert receiver_tx.counterparty == "u_alice"


def test_transfer_to_same_wallet_raises_value_error():
    wallet = Wallet("u_alice")
    wallet.deposit("100.00")

    with pytest.raises(ValueError):
        wallet.transfer_to(wallet, "10.00")

    assert wallet.balance == Decimal("100.00")


def test_transfer_to_insufficient_funds_is_atomic():
    sender = Wallet("u_alice")
    receiver = Wallet("u_bob")
    sender.deposit("50.00")

    with pytest.raises(ValueError):
        sender.transfer_to(receiver, "100.00")

    assert sender.balance == Decimal("50.00")
    assert receiver.balance == Decimal("0.00")
    assert receiver.transactions == ()