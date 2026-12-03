import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

hasher = PasswordHasher()


def hash_password(password: str):
    return hasher.hash(password)


def check_password(stored: str, password: str):
    try:
        return hasher.verify(stored, password)
    except (VerificationError, InvalidHashError):
        return False


def new_token():
    return secrets.token_urlsafe(32)


def digest(token: str):
    return hashlib.sha256(token.encode()).hexdigest()
