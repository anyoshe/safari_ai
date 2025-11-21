#!/usr/bin/env bash
# Increase fs.inotify.max_user_watches persistently for this system
# Usage:
#   sudo bash tools/increase_inotify.sh [TARGET]
# Example:
#   sudo bash tools/increase_inotify.sh 524288

set -euo pipefail
TARGET=${1:-524288}

# Re-run with sudo if not running as root
if [ "$(id -u)" -ne 0 ]; then
  echo "This script requires root. Re-running with sudo..."
  exec sudo bash "$0" "$TARGET"
fi

echo "[safari_ai] Current fs.inotify.max_user_watches: $(sysctl -n fs.inotify.max_user_watches || echo 'unknown')"

echo "[safari_ai] Applying temporary value: $TARGET"
sysctl -w fs.inotify.max_user_watches=$TARGET

# Write a sysctl.d file so the change persists across reboots
CONF_FILE="/etc/sysctl.d/99-safari-inotify.conf"
TMP_FILE="/tmp/99-safari-inotify.conf"

cat > "$TMP_FILE" <<EOF
# Persistently set by SAFARI AI helper on $(date)
fs.inotify.max_user_watches=$TARGET
EOF

mv "$TMP_FILE" "$CONF_FILE"
chmod 644 "$CONF_FILE"

# Reload sysctl settings from all configuration files
sysctl --system >/dev/null 2>&1 || true

NEW_VAL=$(sysctl -n fs.inotify.max_user_watches || echo "unknown")
if [ "$NEW_VAL" = "$TARGET" ]; then
  echo "[safari_ai] Success — new value: $NEW_VAL"
else
  echo "[safari_ai] Warning — value after applying: $NEW_VAL"
  echo "If it differs from $TARGET, try running 'sysctl -w fs.inotify.max_user_watches=$TARGET' manually or inspect $CONF_FILE"
fi

echo "[safari_ai] Created persistent config at: $CONF_FILE"

echo "Done."
