#server_affine
import socket
import threading
from math import gcd

# Alphabet size
M = 26

# Keys (A must be coprime with 26)
A = 5
B = 8

def modinv(a, m):
    """Find modular inverse of a under modulo m"""
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None

A_inv = modinv(A, M)

def affine_encrypt(text):
    result = ""
    for char in text:
        if char.isalpha():
            x = ord(char.upper()) - 65
            enc = (A * x + B) % M
            result += chr(enc + 65)
        else:
            result += char
    return result

def affine_decrypt(cipher):
    result = ""
    for char in cipher:
        if char.isalpha():
            y = ord(char.upper()) - 65
            dec = (A_inv * (y - B)) % M
            result += chr(dec + 65)
        else:
            result += char
    return result

def handle_client(conn, addr):
    print(f"[Server] Connected by {addr}")
    while True:
        data = conn.recv(1024).decode()
        if not data:
            break
        print(f"[Client Encrypted]: {data}")
        decrypted = affine_decrypt(data)
        print(f"[Client]: {decrypted}")

        reply = input("[You]: ")
        encrypted_reply = affine_encrypt(reply)
        conn.sendall(encrypted_reply.encode())
        print(f"[You Encrypted]: {encrypted_reply}")
    conn.close()

def start_server():
    host, port = "127.0.0.1", 65432
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((host, port))
    s.listen()
    print(f"[Server] Listening on {host}:{port}")
    conn, addr = s.accept()
    handle_client(conn, addr)

if __name__ == "__main__":
    start_server()


#client_cipher
import socket
from math import gcd

# Alphabet size
M = 26
#A = 1, B = any value - additive
#A = any value, B = 0 - multiplicative
# Keys (A must be coprime with 26)
A = 5
B = 8

def modinv(a, m):
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None

A_inv = modinv(A, M)

def affine_encrypt(text):
    result = ""
    for char in text:
        if char.isalpha():
            x = ord(char.upper()) - 65
            enc = (A * x + B) % M
            result += chr(enc + 65)
        else:
            result += char
    return result

def affine_decrypt(cipher):
    result = ""
    for char in cipher:
        if char.isalpha():
            y = ord(char.upper()) - 65
            dec = (A_inv * (y - B)) % M
            result += chr(dec + 65)
        else:
            result += char
    return result

def start_client():
    host, port = "127.0.0.1", 65432
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    print(f"[Client] Connected to {host}:{port}")

    while True:
        msg = input("[You]: ")
        encrypted = affine_encrypt(msg)
        s.sendall(encrypted.encode())
        print(f"[You Encrypted]: {encrypted}")

        data = s.recv(1024).decode()
        if not data:
            break
        print(f"[Server Encrypted]: {data}")
        decrypted = affine_decrypt(data)
        print(f"[Server]: {decrypted}")

    s.close()

if __name__ == "__main__":
    start_client()
