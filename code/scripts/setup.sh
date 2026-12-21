#!/usr/bin/env bash
# Initial environment setup for Linux/MacOS workspace (Miniconda)
set -euo pipefail
CODE_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REPO_ROOT="$(cd "$CODE_ROOT/.." && pwd)"
cd "$REPO_ROOT"

ENV_NAME="pde-agents"

if [ -f "${HOME}/miniconda3/etc/profile.d/conda.sh" ]; then
  # shellcheck disable=SC1091
  source "${HOME}/miniconda3/etc/profile.d/conda.sh"
elif [ -f "${HOME}/miniconda/etc/profile.d/conda.sh" ]; then
  # shellcheck disable=SC1091
  source "${HOME}/miniconda/etc/profile.d/conda.sh"
elif command -v conda >/dev/null 2>&1; then
  eval "$(conda shell.bash hook)"
else
  echo "Miniconda was not found. Install it, then rerun this script." >&2
  exit 1
fi

if conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  echo "Conda environment '$ENV_NAME' already exists. Installing requirements..."
  conda activate "$ENV_NAME"
  python -m pip install --upgrade pip
  pip install -r "$CODE_ROOT/requirements.txt"
else
  echo "Creating conda environment '$ENV_NAME'..."
  conda env create -f "$CODE_ROOT/environment.yml"
  conda activate "$ENV_NAME"
fi

if [ ! -f "$CODE_ROOT/.env" ]; then
  cp "$CODE_ROOT/.env.example" "$CODE_ROOT/.env"
  echo "Created code/.env from code/.env.example (mock LLM until you add a key)."
fi

python "$CODE_ROOT/scripts/smoke_test.py"
(cd "$CODE_ROOT" && pytest -q)

echo
echo "Optional: install local Hugging Face stack"
echo "  pip install -r \"$CODE_ROOT/requirements-hf.txt\""
echo "Then run S0 baseline:"
echo "  python \"$CODE_ROOT/scripts/run_react_baseline.py\""

echo
echo "Setup complete."
echo "Activate later with: conda activate $ENV_NAME"
echo "Then run: python code/scripts/smoke_test.py"
