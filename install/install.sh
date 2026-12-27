#!/usr/bin/env sh
# Thin wrapper: runs install.py with whichever Python 3 is available.
# Usage: sh install/install.sh [--dry-run] [verify|uninstall|list] [options]
DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v python3 >/dev/null 2>&1; then exec python3 "$DIR/install.py" "$@"; fi
if command -v python >/dev/null 2>&1; then exec python "$DIR/install.py" "$@"; fi
echo "Python 3.9+ is required. Install it from python.org (or: brew install python), then run again." >&2
exit 1
