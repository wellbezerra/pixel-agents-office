#!/usr/bin/env bash
# Run on the PC: send the Pixel Agents hook and status line to the Pi instead of 127.0.0.1.
# Re-run after any local Pixel Agents server starts, since it reinstalls the hooks and rewrites server.json.
set -euo pipefail
PI="${1:?usage: point-hooks-to-pi.sh <user@lan-ip>}"
HOST="${PI#*@}"
D="$HOME/.pixel-agents"
TOKEN=$(ssh "$PI" 'python3 -c "import json;print(json.load(open(\"$HOME/.pixel-agents/server.json\"))[\"token\"])"')
rm -f "$D"/servers/*.json
umask 077
printf '{"port":3100,"pid":1,"token":"%s","host":"%s","startedAt":0,"servesSpa":true,"protocol":1}\n' "$TOKEN" "$HOST" > "$D/server.json"
for f in claude-hook.js claude-statusline.js; do
  sed -i 's/hostname: "127.0.0.1",/hostname: server.host ?? "127.0.0.1",/' "$D/hooks/$f"
done
sed -i 's/var HOOK_POST_TIMEOUT_MS = 2e3;/var HOOK_POST_TIMEOUT_MS = 300;/' "$D/hooks/claude-hook.js"
sed -i 's/var USAGE_POST_TIMEOUT_MS = 1e3;/var USAGE_POST_TIMEOUT_MS = 300;/' "$D/hooks/claude-statusline.js"
echo "Hooks now post to $HOST:3100"
