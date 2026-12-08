import pytest
from bank_account import (
    BankAccount,
    InsufficientFundsError,
    InvalidAmountError
)


@pytest.fixture
def account():
    return BankAccount(1000)


def test_deposit(account):
    account.deposit(500)
    assert account.balance == 1500


def test_withdraw(account):
    account.withdraw(200)
    assert account.balance == 800


def test_insufficient_funds(account):
    with pytest.raises(InsufficientFundsError):
        account.withdraw(2000)


def test_invalid_deposit(account):
    with pytest.raises(InvalidAmountError):
        account.deposit(-100)


def test_invalid_withdrawal(account):
    with pytest.raises(InvalidAmountError):
        account.withdraw(-100)