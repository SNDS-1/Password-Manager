import os
from cryptography.fernet import Fernet

KEY_FILE = "data/key.key"

def load_key():
    # make sure the folder exists
    os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)

    # if the key file doesn't exist, create it
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key
