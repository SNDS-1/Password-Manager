import json
from credentials import add_credential, view_credentials
from security import load_key
from accounts import create_account, login

# Load stored accounts
try:
    with open("data/accounts.json") as f:
        accounts = json.load(f)
except:
    accounts = {}

# Load stored credentials
try:
    with open("data/credentials.json") as f:
        credentials = json.load(f)
except:
    credentials = {}

# Load encryption key
key = load_key()

def main():
    while True:
        choice = input("1: Create account | 2: Login | 3: Exit: ")

        if choice == "1":
            create_account(accounts)

        elif choice == "2":
            user = login(accounts)
            if user:
                sub = input("1: Add credential | 2: View credentials: ")
                if sub == "1":
                    add_credential(user, credentials, key)
                elif sub == "2":
                    view_credentials(user, credentials, key)

        elif choice == "3":
            break
        else:
            print("Invalid choice.")

    # Save data before exiting
    with open("data/accounts.json", "w") as f:
        json.dump(accounts, f)

    with open("data/credentials.json", "w") as f:
        json.dump(credentials, f)

if __name__ == "__main__":
    main()
