"""Cryptographic helper shared by the demo engine and recovery tool.

Supports two academic demonstration algorithms:
  * AES-256-GCM : authenticated encryption (AEAD)
  * FERNET      : AES-128-CBC + HMAC (cryptography library recipe)

The encrypted output is a small self-describing container so the
recovery tool can decrypt without external state.
"""

from __future__ import annotations

import json
import os
import struct

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.fernet import Fernet

MAGIC = b"LABENC01"


def generate_key(algorithm: str) -> bytes:
    if algorithm == "AES-256-GCM":
        return AESGCM.generate_key(bit_length=256)
    if algorithm == "FERNET":
        return Fernet.generate_key()
    raise ValueError(f"Unsupported algorithm: {algorithm}")


def encrypt_bytes(algorithm: str, key: bytes, plaintext: bytes, metadata: dict) -> bytes:
    """Encrypt *plaintext* into a self-describing container.

    Layout: MAGIC | uint32 header_len | header(json) | ciphertext
    The header carries the algorithm and (for AES-GCM) the nonce, so the
    recovery utility needs only the key plus the container.
    """
    header = dict(metadata)
    header["algorithm"] = algorithm

    if algorithm == "AES-256-GCM":
        nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        header["nonce"] = nonce.hex()
    elif algorithm == "FERNET":
        ciphertext = Fernet(key).encrypt(plaintext)
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    header_bytes = json.dumps(header).encode("utf-8")
    return MAGIC + struct.pack(">I", len(header_bytes)) + header_bytes + ciphertext


def parse_container(blob: bytes) -> tuple[dict, bytes]:
    """Split a container into (header, ciphertext)."""
    if blob[:8] != MAGIC:
        raise ValueError("Not a valid LABENC container")
    header_len = struct.unpack(">I", blob[8:12])[0]
    header = json.loads(blob[12:12 + header_len].decode("utf-8"))
    ciphertext = blob[12 + header_len:]
    return header, ciphertext


def decrypt_container(key: bytes, blob: bytes) -> bytes:
    """Decrypt a container produced by :func:`encrypt_bytes`."""
    header, ciphertext = parse_container(blob)
    algorithm = header["algorithm"]
    if algorithm == "AES-256-GCM":
        nonce = bytes.fromhex(header["nonce"])
        return AESGCM(key).decrypt(nonce, ciphertext, None)
    if algorithm == "FERNET":
        return Fernet(key).decrypt(ciphertext)
    raise ValueError(f"Unsupported algorithm: {algorithm}")
