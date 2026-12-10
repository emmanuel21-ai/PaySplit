import base64
import hashlib

from cryptography.fernet import Fernet
from app.core.config import settings

key = base64.urlsafe_b64encode(
    hashlib.sha256(settings.SECRET_KEY.encode()).digest()
)

cipher = Fernet(key)


def encrypt_account_number(account_number: str) -> str:
    return cipher.encrypt(account_number.encode()).decode()


def decrypt_account_number(encrypted_number: str) -> str:
    return cipher.decrypt(encrypted_number.encode()).decode()
