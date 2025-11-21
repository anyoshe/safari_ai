#!/usr/bin/env bash
# Run Streamlit with the file watcher disabled (non-sudo workaround)
# Usage: bash tools/start_streamlit_no_watch.sh
# This sets STREAMLIT_WATCHER_TYPE=none for the process and starts Streamlit.

set -e
cd "$(dirname "${0}")/.." || exit 1
# Activate venv if present
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export STREAMLIT_WATCHER_TYPE=none
# Optionally disable runOnSave (create user config if desired):
# mkdir -p ~/.streamlit
# cat > ~/.streamlit/config.toml <<'CONFIG'
# [server]
# runOnSave = false
# CONFIG

echo "Starting Streamlit with watcher disabled (STREAMLIT_WATCHER_TYPE=$STREAMLIT_WATCHER_TYPE)"
# Start Streamlit
streamlit run frontend/5_AI_Chatbot.py
