#server_aes
import socket
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# AES Key and IV (must be same on both sides)
AES_KEY = b"ThisIsASecretKey"  # 16 bytes
AES_IV = b"ThisIsAnInitVect"   # 16 bytes

def encrypt_message(message):
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV), backend=default_backend())
    encryptor = cipher.encryptor()
    pad_len = 16 - (len(message) % 16)
    padded_msg = message + bytes([pad_len] * pad_len)
    return encryptor.update(padded_msg) + encryptor.finalize()

def decrypt_message(ciphertext):
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_msg = decryptor.update(ciphertext) + decryptor.finalize()
    pad_len = padded_msg[-1]
    return padded_msg[:-pad_len]

def handle_client(conn, addr):
    print(f"[Server] Connected by {addr}")
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
            print(f"[Client Encrypted]: {data.hex()}")  # 🔹 print encrypted
            decrypted = decrypt_message(data).decode()
            print(f"[Client]: {decrypted}")

            reply = input("[You]: ").encode()
            encrypted_reply = encrypt_message(reply)
            print(f"[You Encrypted]: {encrypted_reply.hex()}")  # 🔹 print encrypted
            conn.sendall(encrypted_reply)
        except Exception as e:
            print(f"[Server] Error: {e}")
            break
    conn.close()

def start_server():
    HOST, PORT = "127.0.0.1", 65432
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"[Server] Listening on {HOST}:{PORT}")
        conn, addr = s.accept()
        handle_client(conn, addr)

if __name__ == "__main__":
    start_server()




#client_aes
import socket
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

AES_KEY = b"ThisIsASecretKey"  # Same as server
AES_IV = b"ThisIsAnInitVect"   # Same as server

def encrypt_message(message):
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV), backend=default_backend())
    encryptor = cipher.encryptor()
    pad_len = 16 - (len(message) % 16)
    padded_msg = message + bytes([pad_len] * pad_len)
    return encryptor.update(padded_msg) + encryptor.finalize()

def decrypt_message(ciphertext):
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CBC(AES_IV), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_msg = decryptor.update(ciphertext) + decryptor.finalize()
    pad_len = padded_msg[-1]
    return padded_msg[:-pad_len]

def start_client():
    HOST, PORT = "127.0.0.1", 65432
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print(f"[Client] Connected to {HOST}:{PORT}")
        while True:
            msg = input("[You]: ").encode()
            encrypted_msg = encrypt_message(msg)
            print(f"[You Encrypted]: {encrypted_msg.hex()}")  # 🔹 print encrypted
            s.sendall(encrypted_msg)

            data = s.recv(1024)
            print(f"[Server Encrypted]: {data.hex()}")  # 🔹 print encrypted
            decrypted = decrypt_message(data).decode()
            print(f"[Server]: {decrypted}")

if __name__ == "__main__":
    start_client()

