import pytest

from datapulse.security.passwords import (
    hash_password,
    password_needs_rehash,
    verify_password,
)


def test_password_is_hashed():
    password = "DataPulse_Test_Password_123!"

    password_hash = hash_password(password)

    assert password_hash != password
    assert password_hash.startswith("$argon2id$")


def test_correct_password_verifies():
    password = "DataPulse_Test_Password_123!"

    password_hash = hash_password(password)

    assert verify_password(password, password_hash) is True


def test_incorrect_password_does_not_verify():
    password_hash = hash_password("CorrectPassword123!")

    assert verify_password("WrongPassword123!", password_hash) is False


def test_invalid_hash_does_not_verify():
    assert verify_password("password", "invalid-hash") is False


def test_empty_password_is_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_password_hash_rehash_check():
    password_hash = hash_password("DataPulse_Test_Password_123!")

    assert password_needs_rehash(password_hash) is False
