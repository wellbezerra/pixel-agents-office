#!/usr/bin/env bash
# Run on the Pi: start Pixel Agents in Docker, bound to the LAN address only, restarting on boot.
# Needs the patched install in ~/.local/share/pixel-agents-local (scripts/install.sh, or rsync it from the PC).
set -euo pipefail
HOST="${1:?usage: run-on-pi.sh <lan-ip>}"
docker rm -f pixel-agents >/dev/null 2>&1 || true
docker run -d --name pixel-agents --restart unless-stopped --network host --user "$(id -u):$(id -g)" \
  -e HOME="$HOME" -e TZ="${TZ:-America/Sao_Paulo}" \
  -v "$HOME/.local/share/pixel-agents-local:$HOME/.local/share/pixel-agents-local:ro" \
  -v "$HOME/.pixel-agents:$HOME/.pixel-agents" \
  -v "$HOME/.claude:$HOME/.claude" \
  node:22-bookworm-slim \
  node "$HOME/.local/share/pixel-agents-local/node_modules/pixel-agents/dist/cli.js" --host "$HOST" --port 3100 --no-terminal
