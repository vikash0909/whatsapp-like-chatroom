# server.py
import socket
import sqlite3
from aesoperations import decrypt_aes
from derivepassword import generate_encryption_key
from db import setup_database, store_message

PASSWORD = "mypassword"
key = generate_encryption_key(PASSWORD)

def start_server():
    setup_database()
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('127.0.0.1', 65432))
    server_socket.listen(5)
    print("Server listening on port 65432...")

    while True:
        conn, addr = server_socket.accept()
        print(f"Connection from {addr}")

        # Receive IV (16 bytes)
        iv = conn.recv(16)

        # Receive username length + data
        uname_len = int.from_bytes(conn.recv(4), "big")
        enc_username = conn.recv(uname_len)

        # Receive message length + data
        msg_len = int.from_bytes(conn.recv(4), "big")
        enc_message = conn.recv(msg_len)

        # Decrypt for verification
        username = decrypt_aes(key, iv, enc_username)
        message = decrypt_aes(key, iv, enc_message)
        print(f"[{username}] -> {message}")

        # Store only encrypted
        store_message(enc_username, enc_message, iv)

        conn.close()

if __name__ == "__main__":
    start_server()
