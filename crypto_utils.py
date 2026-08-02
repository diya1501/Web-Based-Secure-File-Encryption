from cryptography.fernet import Fernet
from Crypto.Cipher import DES, AES as CryptoAES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import base64
import os
from Crypto.Hash import SHA256

# ==================== AES ENCRYPTION ====================

def generate_aes_key():
    """Generate AES key using Fernet (AES-128)"""
    return Fernet.generate_key()

def encrypt_aes(data, key):
    """Encrypt data using AES"""
    fernet = Fernet(key)
    return fernet.encrypt(data)

def decrypt_aes(encrypted_data, key):
    """Decrypt data using AES"""
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_data)


# ==================== DES ENCRYPTION ====================

def generate_des_key():
    """Generate 8-byte DES key"""
    return get_random_bytes(8)

def encrypt_des(data, key):
    """Encrypt data using DES"""
    cipher = DES.new(key, DES.MODE_ECB)
    # Pad data to be multiple of 8 bytes
    padded_data = pad(data, DES.block_size)
    encrypted = cipher.encrypt(padded_data)
    return base64.b64encode(encrypted)

def decrypt_des(encrypted_data, key):
    """Decrypt data using DES"""
    cipher = DES.new(key, DES.MODE_ECB)
    encrypted_bytes = base64.b64decode(encrypted_data)
    decrypted = cipher.decrypt(encrypted_bytes)
    # Remove padding
    return unpad(decrypted, DES.block_size)


# ==================== RSA ENCRYPTION ====================

def generate_rsa_keys():
    """Generate 2048-bit RSA public and private keys"""
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    return private_key, public_key


def encrypt_rsa(message: bytes, public_key: bytes) -> bytes:
    """Encrypt message using RSA public key (OAEP + SHA256)"""
    rsa_key = RSA.import_key(public_key)
    cipher = PKCS1_OAEP.new(rsa_key, hashAlgo=SHA256)
    encrypted_data = cipher.encrypt(message)
    return base64.b64encode(encrypted_data)  # Text-safe output


def decrypt_rsa(ciphertext_b64: bytes, private_key: bytes) -> bytes:
    """Decrypt base64 ciphertext using RSA private key (OAEP + SHA256)"""
    rsa_key = RSA.import_key(private_key)
    cipher = PKCS1_OAEP.new(rsa_key, hashAlgo=SHA256)
    ciphertext = base64.b64decode(ciphertext_b64)
    return cipher.decrypt(ciphertext)

# ==================== FILE OPERATIONS ====================

def encrypt_file(file_path, algorithm='aes', key=None):
    """
    Encrypt a file with specified algorithm
    Returns: (encrypted_data, key_data)
    """
    with open(file_path, 'rb') as f:
        data = f.read()
    
    if algorithm == 'aes':
        if key is None:
            key = generate_aes_key()
        encrypted = encrypt_aes(data, key)
        return encrypted, key
    
    elif algorithm == 'des':
        if key is None:
            key = generate_des_key()
        encrypted = encrypt_des(data, key)
        return encrypted, base64.b64encode(key)
    
    elif algorithm == 'rsa':
        if key is None:
            private_key, public_key = generate_rsa_keys()
        else:
            private_key, public_key = key
        encrypted = encrypt_rsa(data, public_key)
        return encrypted, (private_key, public_key)
    
    raise ValueError(f"Unknown algorithm: {algorithm}")


def decrypt_file(encrypted_data, algorithm, key):
    """
    Decrypt data with specified algorithm
    Returns: decrypted_data
    """
    if algorithm == 'aes':
        return decrypt_aes(encrypted_data, key)
    
    elif algorithm == 'des':
        key_bytes = base64.b64decode(key)
        return decrypt_des(encrypted_data, key_bytes)
    
    elif algorithm == 'rsa':
        return decrypt_rsa(encrypted_data, key)
    
    raise ValueError(f"Unknown algorithm: {algorithm}")