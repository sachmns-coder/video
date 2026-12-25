#!/usr/bin/env bash
# Réinstalle les outils de montage. À relancer dans chaque nouvelle machine.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ffmpeg manque : installe-le d'abord (apt install ffmpeg / brew install ffmpeg)"; exit 1; }
command -v uv >/dev/null || { echo "uv manque : voir https://docs.astral.sh/uv/"; exit 1; }
[ -x .venv/bin/python ] || uv venv --python 3.12 .venv
uv pip install -q --python .venv/bin/python -r requirements.txt
npm ci --no-audit --no-fund
source env.sh
# Découpage des phrases pour WhisperX (l'option autorise ce téléchargement à travers un proxy)
NLTK_ALLOW_PROXIED_URLOPEN=1 python -c "import nltk,sys; sys.exit(not nltk.download('punkt_tab', quiet=True))"
whisperx --version > .venv/.deps-ok   # repère attendu par claude-video
echo "Outils prêts. Charge-les avec : source env.sh"
