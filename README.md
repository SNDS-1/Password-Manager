# Password Manager

A secure password manager built in Python with a graphical user interface.

## 🛡️ Features
- Create user accounts with SHA-256 hashed passwords.  
- Two-factor authentication (2FA) using TOTP compatible with Google Authenticator.  
- Store credentials (website + username + password) encrypted using Fernet (AES-128) and a single encryption key.  
- Graphical User Interface built with Tkinter:  
  - Create account & set up 2FA  
  - Login with username, password and 6-digit code  
  - Dashboard to add/view encrypted credentials  
  - Copyable TOTP code on setup for testing  
- Data stored in JSON files:  
  - `data/accounts.json`  
  - `data/credentials.json`  
  - `data/key.key`  

## 🧰 Technologies
- Python 3.x  
- `pyotp` – for TOTP 2FA  
- `cryptography` – for encryption  
- `tkinter` – for GUI (built-in with Python)  
- JSON files for data persistence  

## 🚀 Installation & Usage
1. Clone the repository: `git clone https://github.com/YourName/password-manager.git`  
2. Navigate into the folder: `cd password-manager`  
3. Install dependencies:
   ```bash
   pip install pyotp cryptography
