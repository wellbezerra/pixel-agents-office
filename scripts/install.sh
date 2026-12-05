#!/usr/bin/env bash
# Install pixel-agents 1.6.0 into ~/.local/share/pixel-agents-local, patch it and add the extra floor tiles.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${PIXEL_AGENTS_LOCAL:-$HOME/.local/share/pixel-agents-local}"
mkdir -p "$DEST"
npm install --prefix "$DEST" --no-save --ignore-scripts pixel-agents@1.6.0 >/dev/null
PKG="$DEST/node_modules/pixel-agents"
python3 "$ROOT/scripts/apply_patches.py" "$PKG"
cp "$ROOT"/assets/floors/floor_*.png "$PKG/dist/assets/floors/"
mkdir -p "$HOME/.pixel-agents"
for f in gen_layout.py projects.json characters.json; do
  [ -e "$HOME/.pixel-agents/$f" ] || cp "$ROOT/office/$f" "$HOME/.pixel-agents/$f"
done
echo "Installed. Start with: node $PKG/dist/cli.js --host 127.0.0.1 --port 3100"
