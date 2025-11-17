import hashlib
import pyotp
import json
import os

ACCOUNTS_FILE = "data/accounts.json"

# ensure accounts.json exists
if not os.path.exists(ACCOUNTS_FILE):
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump({}, f)

# load accounts
with open(ACCOUNTS_FILE, "r") as f:
    password_manager = json.load(f)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def save_accounts():
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(password_manager, f)


def create_account(password_manager):
    username = input("Choose a username: ")
    password = input("Choose a password: ")

    hashed = hash_password(password)
    secret = pyotp.random_base32()

    # Save the account
    password_manager[username] = {
        "password": hashed,
        "2fa_secret": secret
    }

    save_accounts()

    print("\nAccount created successfully!")
    print("====================================")
    print("⚠️ IMPORTANT: Set up your 2FA now.")
    print("Add this secret to Google Authenticator or Authy:\n")
    print(f"➡️ 2FA Secret (save it): {secret}\n")
    print("After adding it to your app,")
    print("enter the 6-digit code from the app to confirm.\n")

    # Ask user to confirm 2FA setup
    totp = pyotp.TOTP(secret)
    user_code = input("Enter the 6-digit code from your Authenticator app: ")

    if totp.verify(user_code, valid_window=1):
        print("\n2FA successfully activated! 🎉")
    else:
        print("\n❌ Incorrect code. 2FA activation failed.")
        print("You must re-create your account.")



def login(password_manager):
    username = input("Username: ")
    password = input("Password: ")

    hashed = hash_password(password)

    if username not in password_manager:
        print("User does not exist.")
        return None

    if password_manager[username]["password"] != hashed:
        print("Incorrect password.")
        return None

    # Now 2FA verification
    secret = password_manager[username]["2fa_secret"]
    totp = pyotp.TOTP(secret)

    code = input("Enter the 6-digit 2FA code from your Authenticator app: ")

    if totp.verify(code, valid_window=1):
        print("✔ Login successful!")
        return username
    else:
        print("❌ Invalid 2FA code.")
        return None
