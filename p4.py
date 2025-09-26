#certificate.py
import subprocess
from pathlib import Path
# Configuration
PRIVATE_KEY_FILE = "private.key"   # private key filename
CERT_FILE = "cert.crt"             # output certificate
KEY_SIZE = 2048                    # RSA key size
VALIDITY_DAYS = 365                # certificate validity
COMMON_NAME = "localhost"          # CN field in certificate
def run(cmd):
    subprocess.run(cmd, check=True)
def generate_private_key(path: Path, key_size=2048):
    print(f"[*] Generating private key ({key_size} bits) at {path} ...")
    run([
        "openssl", "genrsa",
        "-out", str(path),
        str(key_size)
    ])
    print("[+] Private key generated.")
def create_self_signed_cert(key_path: Path, cert_path: Path, cn: str, days=365):
    print(f"[*] Creating self-signed certificate at {cert_path} ...")
    subj = f"/CN={cn}"
    run([
        "openssl", "req", "-new", "-x509",
        "-key", str(key_path),
        "-out", str(cert_path),
        "-days", str(days),
        "-subj", subj
    ])
    print("[+] Self-signed certificate created.")
def main():
    key_path = Path(PRIVATE_KEY_FILE)
    cert_path = Path(CERT_FILE)

    if not key_path.exists():
        generate_private_key(key_path, KEY_SIZE)
    else:
        print(f"[*] Private key already exists: {key_path}")

    create_self_signed_cert(key_path, cert_path, COMMON_NAME, VALIDITY_DAYS)
if __name__ == "__main__":
    main()
#communication-cert.py
import subprocess
from pathlib import Path
CA_KEY = "private.key"
CA_CERT = "cert.crt"
def run(cmd):
    subprocess.run(cmd, check=True)
def create_key_and_csr(key_file, csr_file, subj):
    if not Path(key_file).exists():
        run(["openssl", "genrsa", "-out", key_file, "2048"])
    run(["openssl", "req", "-new", "-key", key_file, "-out", csr_file, "-subj", subj])
def sign_csr(csr_file, cert_file):
    run([
        "openssl", "x509", "-req",
        "-in", csr_file,
        "-CA", CA_CERT,
        "-CAkey", CA_KEY,
        "-CAcreateserial",
        "-out", cert_file,
        "-days", "365"
    ])
def main():
    # Server
    create_key_and_csr("server.key", "server.csr", "/C=US/ST=State/L=City/O=MyOrg/OU=Server/CN=localhost")
    sign_csr("server.csr", "server.crt")
    # Client
    create_key_and_csr("client.key", "client.csr", "/C=US/ST=State/L=City/O=MyOrg/OU=Client/CN=client")
    sign_csr("client.csr", "client.crt")
    create_key_and_csr("tc.key", "tc.csr", "/C=US/ST=State/L=City/O=MyOrg/OU=Client/CN=TC")
    sign_csr("tc.csr", "tc.crt")
if __name__ == "__main__":
    main()
#communication-server.py
import socket
import ssl
HOST = '127.0.0.1'
PORT = 8443
# Paths to server files and CA
SERVER_KEY = "server.key"
SERVER_CERT = "server.crt"
CA_CERT = "cert.crt"
def main():
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(certfile=SERVER_CERT, keyfile=SERVER_KEY)
    context.load_verify_locations(cafile=CA_CERT)
    context.verify_mode = ssl.CERT_REQUIRED  # Require client certificate
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM, 0) as sock:
        sock.bind((HOST, PORT))
        sock.listen(5)
        print(f"[Server] Listening on {HOST}:{PORT}")
        with context.wrap_socket(sock, server_side=True) as ssock:
            conn, addr = ssock.accept()
            print(f"[Server] Connection from {addr}")
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                message = data.decode().strip()
                print(f"[Client]: {message}")
                if message.lower() == "exit":
                    print("[Server] Client disconnected.")
                    break
                reply = input("[Server] Enter reply: ")
                conn.sendall(reply.encode())
                if reply.lower() == "exit":
                    print("[Server] Closing connection.")
                    break
if __name__ == "__main__":
    main()
#communication-client.py
import socket
import ssl
HOST = '127.0.0.1'
PORT = 8443
# Paths to client files and CA
CLIENT_KEY = "client.key"
CLIENT_CERT = "client.crt"
CA_CERT = "cert.crt"
def main():
    context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=CA_CERT)
    context.load_cert_chain(certfile=CLIENT_CERT, keyfile=CLIENT_KEY)
    with socket.create_connection((HOST, PORT)) as sock:
        with context.wrap_socket(sock, server_hostname='localhost') as ssock:
            print("[Client] Connected to server.")
            while True:
                msg = input("[Client] Enter message: ")
                ssock.sendall(msg.encode())
                if msg.lower() == "exit":
                    print("[Client] Closing connection.")
                    break
                data = ssock.recv(1024)
                if not data:
                    break
                reply = data.decode().strip()
                print(f"[Server]: {reply}")
                if reply.lower() == "exit":
                    print("[Client] Server closed connection.")
                    break
if __name__ == "__main__":
    main()






# aes_client.py
import socket
import subprocess
HOST = "127.0.0.1"
PORT = 65432
def run(cmd):
    result = subprocess.run(cmd, capture_output=True, check=True, text=True)
    return result.stdout.strip()
# Generate random key (128-bit) and IV (128-bit)
KEY = run(["openssl", "rand", "-hex", "16"])   # 16 bytes = 128 bits
IV  = run(["openssl", "rand", "-hex", "16"])   # 16 bytes = 128 bits
print("[+] Generated Key:", KEY)
print("[+] Generated IV :", IV)
message = "Hello, AES world with random key & IV!"
# Save plaintext
with open("plain.txt", "w") as f:
    f.write(message)
# Encrypt using OpenSSL
subprocess.run([
    "openssl", "enc", "-aes-128-cbc", "-e",
    "-in", "plain.txt",
    "-out", "cipher.bin",
    "-K", KEY,
    "-iv", IV
], check=True)
# Send ciphertext
with open("cipher.bin", "rb") as f:
    encrypted = f.read()
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))

    # First send KEY and IV as ascii, separated by newline
    s.sendall((KEY + "\n" + IV + "\n").encode())
    # Then send ciphertext
    s.sendall(encrypted)
    print("[+] Encrypted message sent with key & IV!")
# aes_server.py
import socket
import subprocess
HOST = "127.0.0.1"
PORT = 65432
def run(cmd):
    subprocess.run(cmd, check=True)
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen(1)
    print(f"[*] Listening on {HOST}:{PORT} ...")
    conn, addr = s.accept()
    with conn:
        print(f"[+] Connection from {addr}")
        # Receive key + IV first (two lines of text)
        received = b""
        while b"\n" not in received or received.count(b"\n") < 2:
            received += conn.recv(64)
        key, iv, rest = received.split(b"\n", 2)
        KEY = key.decode()
        IV = iv.decode()
        print("[+] Received Key:", KEY)
        print("[+] Received IV :", IV)
        # Save remaining ciphertext (if any)
        with open("cipher.bin", "wb") as f:
            f.write(rest)
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                f.write(chunk)
        # Decrypt
        run([
            "openssl", "enc", "-aes-128-cbc", "-d",
            "-in", "cipher.bin",
            "-out", "decrypted.txt",
            "-K", KEY,
            "-iv", IV
        ])
        with open("decrypted.txt") as f:
            print("[+] Decrypted:", f.read())
            
            
            
            
            
            
            
            
#rsa_client.py
import socket
import subprocess
import os
HOST = "127.0.0.1"
PORT = 65432
PRIVATE_KEY = "private.pem"   # Client's private key for signing
PUBLIC_KEY = "public.pem"     # Server's public key for encryption
def run(cmd):
    subprocess.run(cmd, check=True)
# Generate RSA keys if they don't exist
if not (os.path.exists(PRIVATE_KEY) and os.path.exists(PUBLIC_KEY)):
    print("Generating RSA keys...")
    run(["openssl", "genpkey", "-algorithm", "RSA", "-out", PRIVATE_KEY, "-pkeyopt", "rsa_keygen_bits:2048"])
    run(["openssl", "rsa", "-pubout", "-in", PRIVATE_KEY, "-out", PUBLIC_KEY])
def encrypt_message(message, output_path="message.enc"):
    with open("message.txt", "w") as f:
        f.write(message)
    run([
        "openssl", "pkeyutl",
        "-encrypt",
        "-pubin",
        "-inkey", PUBLIC_KEY,
        "-in", "message.txt",
        "-out", output_path
    ])
def sign_message(message_file="message.txt", signature_file="message.sig"):
    run([
        "openssl", "dgst", "-sha256",
        "-sign", PRIVATE_KEY,
        "-out", signature_file,
        message_file
    ])
message = "Hello, secure world!"
# Write plaintext for signing
with open("message.txt", "w") as f:
    f.write(message)
# Sign the message
sign_message("message.txt", "message.sig")
# Encrypt the message
encrypt_message(message, "msg.enc")
# Send encrypted message and signature to server
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))
    with open("msg.enc", "rb") as f:
        encrypted_bytes = f.read()
    with open("message.sig", "rb") as f:
        signature_bytes = f.read()
    # Send both concatenated (for simplicity)
    s.sendall(len(encrypted_bytes).to_bytes(4, 'big') + encrypted_bytes + signature_bytes)
    print("Encrypted message and signature sent!")
#rsa_server.py
import socket
import subprocess
import os
HOST = "127.0.0.1"
PORT = 65432
PRIVATE_KEY = "private.pem"   # Server's private key for decryption
PUBLIC_KEY_CLIENT = "public.pem"  # Client's public key for signature verification
def run(cmd):
    subprocess.run(cmd, check=True)
def decrypt_message(input_path="received.enc", output_path="decrypted.txt"):
    run([
        "openssl", "pkeyutl",
        "-decrypt",
        "-inkey", PRIVATE_KEY,
        "-in", input_path,
        "-out", output_path
    ])
    with open(output_path, "r") as f:
        return f.read()
def verify_signature(message_file="decrypted.txt", signature_file="message.sig"):
    try:
        run([
            "openssl", "dgst", "-sha256",
            "-verify", PUBLIC_KEY_CLIENT,
            "-signature", signature_file,
            message_file
        ])
        return True
    except subprocess.CalledProcessError:
        return False
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Server listening on {HOST}:{PORT}...")
    conn, addr = s.accept()
    with conn:
        print(f"Connected by {addr}")
        data = conn.recv(8192)
        # Extract lengths
        msg_len = int.from_bytes(data[:4], 'big')
        encrypted_data = data[4:4+msg_len]
        signature_data = data[4+msg_len:]
        with open("received.enc", "wb") as f:
            f.write(encrypted_data)
        with open("message.sig", "wb") as f:
            f.write(signature_data)
        decrypted = decrypt_message("received.enc")
        print("Decrypted message:", decrypted)
        # Verify signature
        with open("decrypted.txt", "rb") as f:
            with open("message.sig", "rb") as sig_f:
                sig_bytes = sig_f.read()
        if verify_signature("decrypted.txt", "message.sig"):
            print("Signature verified successfully!")
        else:
            print("Signature verification failed!")
            





#alice.py
# a.py
import ssl
import socket
HOST = '127.0.0.1'
PORT = 9000
context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile="ca.crt")
context.load_cert_chain(certfile="client.crt", keyfile="client.key")
with socket.create_connection((HOST, PORT)) as sock:
    with context.wrap_socket(sock, server_hostname="TC") as ssock:
        print("[A] Connected to TC")
        while True:
            msg = input("Message to B: ")
            ssock.sendall(msg.encode())
            data = ssock.recv(4096)
            print(f"[A] Received: {data.decode()}")
#bob.py
# b.py
import ssl
import socket
HOST = '127.0.0.1'
PORT = 9000
context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile="ca.crt")
context.load_cert_chain(certfile="server.crt", keyfile="server.key")
with socket.create_connection((HOST, PORT)) as sock:
    with context.wrap_socket(sock, server_hostname="TC") as ssock:
        print("[B] Connected to TC")
        while True:
            data = ssock.recv(4096)
            if data:
                print(f"[B] Received: {data.decode()}")
                reply = input("Reply to A: ")
                ssock.sendall(reply.encode())
# tc.py
import ssl
import socket
HOST = '127.0.0.1'
PORT = 9000
# Create SSL context
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(certfile="tc.crt", keyfile="tc.key")
context.load_verify_locations(cafile="ca.crt")
context.verify_mode = ssl.CERT_REQUIRED
# Store connected clients
clients = {}
with socket.socket(socket.AF_INET, socket.SOCK_STREAM, 0) as sock:
    sock.bind((HOST, PORT))
    sock.listen(5)
    print(f"[TC] Listening on {HOST}:{PORT}")
    while True:
        conn, addr = sock.accept()
        ssl_conn = context.wrap_socket(conn, server_side=True)
        print(f"[TC] Connection from {addr}")
        peer_cert = ssl_conn.getpeercert()
        common_name = dict(x[0] for x in peer_cert['subject'])['commonName']
        clients[common_name] = ssl_conn
        print(f"[TC] Registered: {common_name}")
        while True:
            try:
                data = ssl_conn.recv(4096)
                if not data:
                    break
                print(f"[TC] Received from {common_name}: {data.decode()}")

                # Forward message to the other client
                for client_name, client_conn in clients.items():
                    if client_name != common_name:
                        client_conn.sendall(f"From {common_name}: {data.decode()}".encode())
            except Exception as e:
                print(f"[TC] Error: {e}")
                break
        ssl_conn.close()
        print(f"[TC] {common_name} disconnected")