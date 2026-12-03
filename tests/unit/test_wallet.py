from app.models.wallet import Wallet
import pytest
from decimal import Decimal

def test_create_wallet_default_values():
    wallet = Wallet("freec")

    assert wallet.user_id == "freec"
    assert wallet.balance == Decimal("0.00")
    assert wallet.transactions == ()
    assert wallet.positions == ()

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
        ("   ", ValueError)
    ],
)
def test_validate_value_rejects_invalid_values(raw_value, expected_error):
    with pytest.raises(expected_error):
        Wallet.validate_value(raw_value)


def test_deposit_valid_value_updates_balance():
    wallet = Wallet("freec")
    wallet.deposit("100.00")

    assert wallet.balance == Decimal("100.00")

    wallet.deposit("50.00")

    assert wallet.balance == Decimal("150.00")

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

def test_withdraw_valid_amount_updates_balance():
    wallet = Wallet("freec")

    wallet.deposit("100.00")

    wallet.withdraw("50.00")

    assert wallet.balance == Decimal("50.00")

    wallet.withdraw("25.00")

    assert wallet.balance == Decimal("25.00")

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
