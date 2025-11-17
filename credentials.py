from cryptography.fernet import Fernet
import json

def generate_key():
    return Fernet.generate_key()

def encrypt_password(password, key):
    cipher = Fernet(key)
    token = cipher.encrypt(password.encode())
    return token.decode()

def decrypt_password(enc_password, key):
    cipher = Fernet(key)
    plaintext_bytes = cipher.decrypt(enc_password.encode())
    return plaintext_bytes.decode()

def add_credential(username, credentials, key):
    site = input("Website: ")
    site_user = input("Site Username: ")
    site_pass = input("Site Password: ")
    encrypted = encrypt_password(site_pass, key)

    if username not in credentials:
        credentials[username] = {}

    credentials[username][site] = {
        "username": site_user,
        "password": encrypted
    }
    print(f"Credential for {site} added!")

def view_credentials(username, credentials, key):
    if username not in credentials or not credentials[username]:
        print("No credentials stored.")
        return

    for site, data in credentials[username].items():
        decrypted = decrypt_password(data["password"], key)
        print(f"{site} -> {data['username']} / {decrypted}")
