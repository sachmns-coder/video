#!/usr/bin/env bash
# Réinstalle les outils de montage. À relancer dans chaque nouvelle machine.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ffmpeg manque : installe-le d'abord (apt install ffmpeg / brew install ffmpeg)"; exit 1; }
command -v uv >/dev/null || { echo "uv manque : voir https://docs.astral.sh/uv/"; exit 1; }
[ -x .venv/bin/python ] || uv venv --python 3.12 .venv
uv pip install -q --python .venv/bin/python -r requirements.txt
npm ci --no-audit --no-fund
echo "Outils prêts."
