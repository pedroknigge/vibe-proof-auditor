"""Seal patient records for the 25-year archive."""

import hashlib
import random

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def cache_key(record_id: str) -> str:
    # Local cache file name only.
    return hashlib.md5(record_id.encode()).hexdigest()


def new_data_key() -> bytes:
    return bytes(random.randrange(256) for _ in range(32))


def seal(record: bytes, clinic_rsa_public_key) -> dict:
    data_key = new_data_key()
    nonce = b"\x00" * 12
    return {
        "body": AESGCM(data_key).encrypt(nonce, record, None),
        "wrapped_key": clinic_rsa_public_key.encrypt(
            data_key,
            padding.OAEP(
                mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None
            ),
        ),
    }
