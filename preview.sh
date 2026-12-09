#!/usr/bin/env bash
# Build a client site and serve it for viewing in the Windows browser.
# Usage: ./preview.sh [client-slug] [port]   (defaults: demo-autoservisas 8000)
set -euo pipefail
cd "$(dirname "$0")"
SLUG="${1:-demo-autoservisas}"
PORT="${2:-8000}"
python3 build.py "clients/$SLUG"
echo "Open in your Windows browser: http://localhost:$PORT   (English: http://localhost:$PORT/en/)"
echo "Stop with Ctrl+C"
exec python3 -m http.server "$PORT" --bind 0.0.0.0 -d "dist/$SLUG"
