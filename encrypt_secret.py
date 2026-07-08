#!/usr/bin/env python3
"""Standalone secret encryptor (separate from the app code).

Encrypts passwords with Fernet so they can be stored in the Kubernetes
Secret `mixxrecycled-secret` and decrypted by the app at runtime.

Requires:  pip install cryptography

Run it:    python encrypt_secret.py

- Asks for a Fernet key. Press Enter to auto-generate a brand new one.
- Then encrypts each password you type (input is hidden).
- Prints the key (ENV_CRYPTO_KEY) and every encrypted token.

The SAME key must be stored (plaintext) as ENV_CRYPTO_KEY in the secret,
and the encrypted tokens go in as DB_INT_PASSWD / TIPS_PIN /
TELEPIN_TERMINATION_PASSWORD, etc.
"""
import sys
import getpass

try:
    from cryptography.fernet import Fernet
except ImportError:
    sys.exit("Missing dependency. Run:  pip install cryptography")


def main():
    print("=== Fernet secret encryptor ===\n")

    entered = getpass.getpass("Fernet key (press Enter to generate a NEW one): ").strip()
    if entered:
        try:
            fernet = Fernet(entered.encode())
        except Exception as ex:
            sys.exit(f"Invalid Fernet key: {ex}")
        key = entered
        print(">> Using the key you provided.\n")
    else:
        key = Fernet.generate_key().decode()
        fernet = Fernet(key.encode())
        print(">> Generated a NEW key. SAVE IT — you need it to decrypt.\n")

    print("-" * 64)
    print(f"ENV_CRYPTO_KEY = {key}")
    print("-" * 64 + "\n")

    print("Enter each password to encrypt (blank line to finish):\n")
    while True:
        pw = getpass.getpass("  password (hidden): ").strip()
        if not pw:
            break
        token = fernet.encrypt(pw.encode()).decode()
        # sanity check: it decrypts back to what you typed
        assert fernet.decrypt(token.encode()).decode() == pw
        print(f"  encrypted  -> {token}\n")

    print("Done.")
    print("Store ENV_CRYPTO_KEY (plaintext) and each encrypted value in mixxrecycled-secret.")


if __name__ == "__main__":
    main()
