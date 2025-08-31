# aesoperations.py
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

def encrypt_aes(key, plaintext):
    iv = os.urandom(16)  # 16-byte random IV
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext.encode(), AES.block_size))
    return iv, ciphertext

def decrypt_aes(key, iv, ciphertext):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return plaintext.decode()
