from cryptography.fernet import Fernet
from dotenv import load_dotenv
import os

load_dotenv()

FERNET_KEY = os.getenv("FERNET_KEY")
if FERNET_KEY:
    fernet = Fernet(FERNET_KEY.encode())
else:
    fernet = Fernet(Fernet.generate_key())


def encrypt_value(value: str) -> str:
    return fernet.encrypt(value.encode()).decode()


def decrypt_value(encrypted_value: str) -> str:
    return fernet.decrypt(encrypted_value.encode()).decode()
