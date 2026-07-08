#!/usr/bin/env python3
"""Standalone secret encryptor (separate from the app code).

Encrypts passwords with Fernet so they can be stored in the Kubernetes
Secret `mixxrecycled-secret` and decrypted by the app at runtime.


Requires:  pip install cryptography

Run it:    python encrypt_secret.py

- Asks for a Fernet key. Press Enter to auto-generate a brand new one.
- Then encrypts each password you type (input is visible so pasting works).
- Prints the key (ENV_CRYPTO_KEY), each password, and every encrypted token.
- Also saves the same output to encrypted_output.txt.

The SAME key must be stored (plaintext) as ENV_CRYPTO_KEY in the secret,
and the encrypted tokens go in as DB_INT_PASSWD / TIPS_PIN /
TELEPIN_TERMINATION_PASSWORD, etc.
"""
import sys

try:
    from cryptography.fernet import Fernet
except ImportError:
    sys.exit("Missing dependency. Run:  pip install cryptography")

# Where the encrypted results are saved (in addition to being printed).
OUTPUT_FILE = "encrypted_output.txt"


def main():
    print("=== Fernet secret encryptor ===\n")

    # Everything printed to the terminal is also collected here and written
    # to a text file at the end.
    lines = []

    def emit(text=""):
        """Print to the terminal and record for the output file."""
        print(text)
        lines.append(text)

    entered = input("Fernet key (press Enter to generate a NEW one): ").strip()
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

    # Visible input so pasted passwords come through reliably.
    pw = input("Password to encrypt: ").strip()
    if not pw:
        sys.exit("No password entered. Nothing to do.")

    token = fernet.encrypt(pw.encode()).decode()
    # sanity check: it decrypts back to what you typed
    assert fernet.decrypt(token.encode()).decode() == pw

    # Print the key, the password, and the encrypted token together.
    emit("-" * 64)
    emit(f"ENV_CRYPTO_KEY = {key}")
    emit(f"PASSWORD       = {pw}")
    emit(f"ENCRYPTED      = {token}")
    emit("-" * 64)

    # Write everything shown above to a text file as well.
    with open(OUTPUT_FILE, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"\n>> Results also written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
