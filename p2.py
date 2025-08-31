#server_rsa

import socket
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

HOST, PORT = "127.0.0.1", 50007

# Generate server keypair
server_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
server_public_key = server_private_key.public_key()

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(1)
        print(f"Server listening on {HOST}:{PORT}")
        conn, addr = s.accept()
        with conn:
            print("Connected by", addr)

            # Step 1: send server public key to client
            conn.sendall(server_public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ))

            # Step 2: receive client public key
            client_pub_data = conn.recv(4096)
            client_public_key = serialization.load_pem_public_key(client_pub_data)

            while True:
                # Step 3: receive encrypted message from client
                data = conn.recv(4096)
                if not data:
                    break
                print("Encrypted message received:", data.hex())

                plaintext = server_private_key.decrypt(
                    data,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                print("Client says (decrypted):", plaintext.decode())

                # Step 4: reply encrypted with client’s public key
                reply = input("Enter server reply: ")
                ciphertext = client_public_key.encrypt(
                    reply.encode(),
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                print("Encrypted reply sent:", ciphertext.hex())
                conn.sendall(ciphertext)

if __name__ == "__main__":
    start_server()


#client_rsa
import socket
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes

HOST, PORT = "127.0.0.1", 50007

# Generate client keypair
client_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)
client_public_key = client_private_key.public_key()

def start_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        # Step 1: get server public key
        server_pub_data = s.recv(4096)
        server_public_key = serialization.load_pem_public_key(server_pub_data)

        # Step 2: send client public key to server
        s.sendall(client_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

        while True:
            # Step 3: send encrypted message to server
            msg = input("Enter message for server: ")
            ciphertext = server_public_key.encrypt(
                msg.encode(),
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            print("Encrypted message sent:", ciphertext.hex())
            s.sendall(ciphertext)

            # Step 4: receive encrypted reply from server
            reply_data = s.recv(4096)
            print("Encrypted reply received:", reply_data.hex())

            reply_plain = client_private_key.decrypt(
                reply_data,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            print("Server says (decrypted):", reply_plain.decode())

if __name__ == "__main__":
    start_client()

