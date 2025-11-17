import tkinter as tk
from tkinter import messagebox
import pyotp
import hashlib
import json
import os
from cryptography.fernet import Fernet
from security import load_key
from credentials import encrypt_password, decrypt_password

key = load_key()

# Load accounts
ACCOUNTS_FILE = "data/accounts.json"
if not os.path.exists(ACCOUNTS_FILE):
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump({}, f)
with open(ACCOUNTS_FILE, "r") as f:
    password_manager = json.load(f)

# Load credentials
CREDENTIALS_FILE = "data/credentials.json"
if not os.path.exists(CREDENTIALS_FILE):
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump({}, f)
with open(CREDENTIALS_FILE, "r") as f:
    credentials = json.load(f)

# Utilities
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def save_accounts():
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(password_manager, f)

def save_credentials():
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(credentials, f)

# Backend account functions
def gui_create_account(username, password):
    if username in password_manager:
        return False, "Username already exists."
    hashed = hash_password(password)
    secret = pyotp.random_base32()
    password_manager[username] = {
        "password": hashed,
        "2fa_secret": secret
    }
    save_accounts()
    return True, secret

def gui_login(username, password, code):
    if username not in password_manager:
        return False
    hashed = hash_password(password)
    stored_hash = password_manager[username]["password"]
    stored_secret = password_manager[username]["2fa_secret"]
    if hashed != stored_hash:
        return False
    totp = pyotp.TOTP(stored_secret)
    return totp.verify(code, valid_window=1)

# Tkinter GUI
root = tk.Tk()
root.title("Password Manager")
root.geometry("450x450")

def clear_frame():
    for widget in root.winfo_children():
        widget.destroy()

# Home
def show_home():
    clear_frame()
    tk.Label(root, text="Password Manager", font=("Arial", 20)).pack(pady=20)
    tk.Button(root, text="Create Account", width=25, command=show_create).pack(pady=10)
    tk.Button(root, text="Login", width=25, command=show_login_page).pack(pady=10)

# Create Account
def show_create():
    clear_frame()
    tk.Label(root, text="Create Account", font=("Arial", 16)).pack(pady=15)

    tk.Label(root, text="Username").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    tk.Label(root, text="Password").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()

    # Container for TOTP display
    totp_frame = tk.Frame(root)
    totp_frame.pack(pady=10)

    def create():
        username = username_entry.get()
        password = password_entry.get()
        ok, secret = gui_create_account(username, password)

        if ok:
            totp = pyotp.TOTP(secret)
            current_code = totp.now()

            # Clear previous TOTP frame if exists
            for widget in totp_frame.winfo_children():
                widget.destroy()

            tk.Label(totp_frame, text=f"2FA Secret:\n{secret}").pack()
            tk.Label(totp_frame, text="Your current 6-digit code (copyable):").pack(pady=5)

            # Use Entry widget so user can copy
            code_entry = tk.Entry(totp_frame, justify="center", font=("Arial", 14))
            code_entry.pack()
            code_entry.insert(0, current_code)
            code_entry.config(state="readonly")  # prevent editing, still selectable

            tk.Label(totp_frame, text="⚠️ Code changes every 30 seconds").pack(pady=5)

        else:
            messagebox.showerror("Error", secret)

    tk.Button(root, text="Create", command=create).pack(pady=10)
    tk.Button(root, text="Back", command=show_home).pack()


# Login Page
def show_login_page():
    clear_frame()
    tk.Label(root, text="Login", font=("Arial", 16)).pack(pady=15)
    tk.Label(root, text="Username").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()
    tk.Label(root, text="Password").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()
    tk.Label(root, text="2FA Code (6 digits)").pack()
    code_entry = tk.Entry(root)
    code_entry.pack()

    def login_action():
        username = username_entry.get()
        password = password_entry.get()
        code = code_entry.get()
        if gui_login(username, password, code):
            show_dashboard(username)
        else:
            messagebox.showerror("Error", "Invalid username, password, or 2FA code.")

    tk.Button(root, text="Login", command=login_action).pack(pady=10)
    tk.Button(root, text="Back", command=show_home).pack()

# Dashboard
def show_dashboard(username):
    clear_frame()
    tk.Label(root, text=f"Welcome, {username}", font=("Arial", 18)).pack(pady=20)
    tk.Button(root, text="Add Credential", width=25,
              command=lambda: show_add_credential(username)).pack(pady=10)
    tk.Button(root, text="View Credentials", width=25,
              command=lambda: show_view_credentials(username)).pack(pady=10)
    tk.Button(root, text="Logout", width=25, command=show_home).pack(pady=10)

# Add Credential
def show_add_credential(username):
    clear_frame()
    tk.Label(root, text="Add Credential", font=("Arial", 16)).pack(pady=15)
    tk.Label(root, text="Website").pack()
    site_entry = tk.Entry(root)
    site_entry.pack()
    tk.Label(root, text="Site Username").pack()
    site_user_entry = tk.Entry(root)
    site_user_entry.pack()
    tk.Label(root, text="Site Password").pack()
    site_pass_entry = tk.Entry(root, show="*")
    site_pass_entry.pack()

    def add():
        site = site_entry.get()
        site_user = site_user_entry.get()
        site_pass = site_pass_entry.get()
        encrypted = encrypt_password(site_pass, key)
        if username not in credentials:
            credentials[username] = {}
        credentials[username][site] = {
            "username": site_user,
            "password": encrypted
        }
        save_credentials()
        messagebox.showinfo("Success", "Credential added!")
        show_dashboard(username)

    tk.Button(root, text="Save", command=add).pack(pady=10)
    tk.Button(root, text="Back", command=lambda: show_dashboard(username)).pack()

# View Credentials
def show_view_credentials(username):
    clear_frame()
    tk.Label(root, text="Your Credentials", font=("Arial", 16)).pack(pady=10)
    frame = tk.Frame(root)
    frame.pack(fill="both", expand=True)
    box = tk.Text(frame, wrap="word")
    box.pack(fill="both", expand=True)

    if username not in credentials or not credentials[username]:
        box.insert("end", "No credentials stored.")
    else:
        for site, data in credentials[username].items():
            dec_pass = decrypt_password(data["password"], key)
            box.insert("end", f"{site}\n  Username: {data['username']}\n  Password: {dec_pass}\n\n")

    tk.Button(root, text="Back", command=lambda: show_dashboard(username)).pack(pady=10)

# Start GUI
show_home()
root.mainloop()
