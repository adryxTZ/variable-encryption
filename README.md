# Variable Encryption

A small, standalone command-line tool for encrypting secrets (passwords, PINs,
API credentials) with [Fernet](https://cryptography.io/en/latest/fernet/)
symmetric encryption. The encrypted tokens are safe to store in a Kubernetes
`Secret` (e.g. `mixxrecycled-secret`) and are decrypted by the application at
runtime using the same key.

The tool is deliberately **separate from the application code** — you run it
once, offline, to generate the key and the encrypted values, then paste those
into your secret store.

## How it works

- Fernet uses AES-128 in CBC mode with an HMAC-SHA256 signature for
  authentication. It guarantees that a token cannot be read or tampered with
  without the key.
- One key (`ENV_CRYPTO_KEY`) is used for both encryption and decryption.
- The key is stored **in plaintext** in the secret; the passwords are stored
  **encrypted**. Anyone with the key can decrypt, so protect it accordingly.

## Requirements

- Python 3.7+
- The [`cryptography`](https://pypi.org/project/cryptography/) package

## Quick start

Use the bundled runner scripts — they create a virtual environment, install the
requirements, and launch the tool in one step.

**Windows (PowerShell):**

```powershell
./run.ps1
```

> If PowerShell blocks the script, allow it for the current session first:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

**macOS / Linux:**

```bash
chmod +x run.sh   # first time only
./run.sh
```

## Manual setup

If you prefer to do it by hand:

```bash
# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python encrypt_secret.py
```

The script will:

1. Ask for a Fernet key.
   - Press **Enter** to auto-generate a brand-new key.
   - Or paste an existing key to reuse it (so previously encrypted values still
     decrypt).
2. Print the key as `ENV_CRYPTO_KEY`. **Save this** — without it the encrypted
   values cannot be recovered.
3. Prompt for each password to encrypt (input is hidden). Enter a blank line to
   finish.
4. Print an encrypted token for each password. Each token is verified to decrypt
   back to the original before it is shown.
5. Save the same output (key + encrypted tokens) to `encrypted_output.txt` in
   addition to printing it. **This file contains the plaintext key** — it is
   git-ignored; delete it once you have copied the values into your secret.

### Example session

```
=== Fernet secret encryptor ===

Fernet key (press Enter to generate a NEW one):
>> Generated a NEW key. SAVE IT — you need it to decrypt.

----------------------------------------------------------------
ENV_CRYPTO_KEY = 5nQ2v...redacted...=
----------------------------------------------------------------

Enter each password to encrypt (blank line to finish):

  password (hidden):
  encrypted  -> gAAAAAB...redacted...

  password (hidden):
Done.
Store ENV_CRYPTO_KEY (plaintext) and each encrypted value in mixxrecycled-secret.
```

## Storing the results

Put the values into your Kubernetes secret. The plaintext key goes in
`ENV_CRYPTO_KEY`; the encrypted tokens go in the individual variables the app
reads, for example:

| Secret key                     | Value                    |
| ------------------------------ | ------------------------ |
| `ENV_CRYPTO_KEY`               | the plaintext Fernet key |
| `DB_INT_PASSWD`                | an encrypted token       |
| `TIPS_PIN`                     | an encrypted token       |
| `TELEPIN_TERMINATION_PASSWORD` | an encrypted token       |

## Security notes

- **Never commit keys or `.env` files.** The included `.gitignore` excludes
  common secret file patterns, but the key printed to your terminal is your
  responsibility to handle safely.
- The key and encrypted values are only as safe as the terminal/history they are
  produced in. Clear your shell history if needed.
- Rotating the key means re-encrypting every value with the new key.
