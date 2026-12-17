#!/usr/bin/env bash
# Initial environment setup for Linux institute workspace
set -euo pipefail
cd "$(dirname "$0")/.."

echo "Creating virtual environment..."
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example (mock LLM until you add a key)."
fi

python scripts/smoke_test.py
pytest -q

echo
echo "Setup complete."
echo "Activate later with: source .venv/bin/activate"
echo "Then run: python scripts/smoke_test.py"
