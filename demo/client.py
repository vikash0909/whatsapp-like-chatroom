import socket
from aesoperations import encrypt_aes
from derivepassword import generate_encryption_key

PASSWORD = "mypassword"
key = generate_encryption_key(PASSWORD)

def send_message(username, message):
    # Use SAME IV for username and message
    from Crypto.Cipher import AES
    import os
    iv = os.urandom(16)

    # Encrypt username and message with same IV
    from Crypto.Util.Padding import pad
    from Crypto.Cipher import AES

    cipher1 = AES.new(key, AES.MODE_CBC, iv)
    enc_username = cipher1.encrypt(pad(username[:16].encode(), AES.block_size))

    cipher2 = AES.new(key, AES.MODE_CBC, iv)
    enc_message = cipher2.encrypt(pad(message.encode(), AES.block_size))

    # Build packet
    packet = iv
    packet += len(enc_username).to_bytes(4, "big") + enc_username
    packet += len(enc_message).to_bytes(4, "big") + enc_message

    # Send
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(('127.0.0.1', 65432))
    s.sendall(packet)
    s.close()

if __name__ == "__main__":
    send_message("Alice", "Hello Bob, this is secure!")
