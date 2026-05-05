from service import get_account


def test_get_account_happy_path():
    assert get_account("acct_123") == {"id": "acct_123"}

