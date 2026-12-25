# À charger avant tout montage : source env.sh (depuis la racine du dépôt)
export PATH="$PWD/.venv/bin:$PATH"
# Pas de télémétrie
export HYPERFRAMES_NO_TELEMETRY=1 PYANNOTE_METRICS_ENABLED=false
# Téléchargement classique des modèles (le protocole Xet est bloqué en session cloud)
export HF_HUB_DISABLE_XET=1
# claude-video : analyse sur la machine, transcription par WhisperX
export WATCH_ENGINE=local WATCH_DETAIL=balanced WATCH_WHISPER_BACKEND=whisperx
export WATCH_WHISPERX_BIN="$PWD/.venv/bin/whisperx" WATCH_WHISPERX_MODEL=small WATCH_WHISPERX_LANGUAGE=fr
# En session cloud, le proxy remplace cette valeur par la vraie clé
if [ "${CLAUDE_CODE_REMOTE:-}" = true ]; then export ELEVENLABS_API_KEY="${ELEVENLABS_API_KEY:-proxy-injected}"; fi
