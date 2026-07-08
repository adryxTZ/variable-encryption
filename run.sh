#!/usr/bin/env bash
# Sets up a virtual environment, installs requirements, and runs the encryptor.
# Usage:  ./run.sh
set -euo pipefail

cd "$(dirname "$0")"

# Create the venv once
if [ ! -d ".venv" ]; then
    echo ">> Creating virtual environment (.venv)..."
    python3 -m venv .venv
fi

# Activate it
# shellcheck disable=SC1091
source .venv/bin/activate

# Install / update dependencies
echo ">> Installing requirements..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Run the tool
echo ">> Starting encryptor..."
echo
python encrypt_secret.py
