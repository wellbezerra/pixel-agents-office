# pixel-agents-office

Local customisations of [Pixel Agents](https://github.com/pixel-agents-hq/pixel-agents) 1.6.0 (MIT) used to watch
the agents of every Maestri workspace in one pixel-art office.

## What it changes

Patches to `dist/cli.js` (`patches/cli-1.6.0.json`, applied only to the pristine 1.6.0 build, checked by SHA-256):

- **Real agent names** for sessions started outside Pixel Agents: the Directory whose path matches the session
  `cwd` or project folder (longest match) names the agent. Upstream leaves this resolver unset in standalone mode.
- **Hidden projects**: sessions of projects marked `"active": false` in `~/.pixel-agents/projects.json` are never
  adopted (watcher, external scan and hook paths).
- **Role outfits** for external sessions: the palette comes from the matching Directory's `characters`.
- **No duplicates / no stale agents**: only the newest session file per project folder is adopted, and only when
  it has a real message in the last 10 minutes (idle sessions keep writing metadata).

Extra floor tiles (`assets/floors`, 16x16 grayscale, colourised by the layout):

| file | tile value | use |
|---|---|---|
| `floor_9.png` | 10 | stairs, inner |
| `floor_10.png` | 11 | threshold, vertical planks |
| `floor_11.png` | 12 | threshold, horizontal planks |
| `floor_12.png` | 13 | stairs, left edge outline |
| `floor_13.png` | 14 | stairs, right edge outline |

Office generator (`office/gen_layout.py`) writes `~/.pixel-agents/layout.json`:

- one room per project in `projects.json` plus a lounge, each with its own design;
- the centre room (Maestro) exactly in the middle of the map;
- rooms on two tiers with staggered edges, joined by wooden hallways with thresholds;
- at most one staircase, landing in a hallway so no room decoration is removed;
- every agent mapped to its project's room; inactive projects to the lounge (and hidden by the patch).

`office/characters.json` has 21 character profiles, three per role, sharing one outfit colour per role
(Maestro gold, planner purple, dev blue, maintainer orange, validator green, reviewer red, PR teal).

## Install

```bash
scripts/install.sh                       # installs pixel-agents@1.6.0 into ~/.local/share/pixel-agents-local and patches it
python3 ~/.pixel-agents/gen_layout.py    # generate the office (optional seed argument)
node ~/.local/share/pixel-agents-local/node_modules/pixel-agents/dist/cli.js --host 127.0.0.1 --port 3100
```

Add Directories (name, path, characters) in the UI or in `~/.pixel-agents/config.json`
(`office/config.example.json` shows the shape). New project: add it to `projects.json`, regenerate, restart.

## Licence

Pixel Agents is MIT-licensed by its authors; this repository only holds patches, original tiles and scripts.

## Serving from a Raspberry Pi

The agents run on the PC; the server runs on the Pi (same user and home on both, so session paths match).
The server only adopts an agent by reading its session file, so the PC sends two things:

- **hook events** straight to the Pi (`pi/point-hooks-to-pi.sh`: the hook and status line post to
  `server.host` with a 300 ms timeout, so a Pi that is down costs about 0.3 s per hook, never more);
- **session files** (`~/.claude/projects`), mirrored every 2 s with `rsync --append-verify`
  (`pi/pixel-agents-mirror`, run as the user service `pi/pixel-agents-mirror.service`).

```bash
# PC: copy the patched install and the office config
rsync -a ~/.local/share/pixel-agents-local/ PI:.local/share/pixel-agents-local/
rsync -a --exclude server.json --exclude servers/ --exclude standalone-token --exclude hooks/ ~/.pixel-agents/ PI:.pixel-agents/
# Pi: start the server (Docker, restarts on boot, LAN address only, no embedded terminal)
pi/run-on-pi.sh 192.168.15.7
# PC: stop any local server, point the hooks at the Pi, start the mirror
pi/point-hooks-to-pi.sh wsb@192.168.15.7
install -m 755 pi/pixel-agents-mirror ~/.local/bin/
install -m 644 pi/pixel-agents-mirror.service ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now pixel-agents-mirror
```

The mirror keeps one SSH master (`~/.ssh/cm-pixel-<user>@<host>`) and reconnects with backoff (10 s to 5 min),
so the Pi's sshd never sees a connection per cycle. Check it and read its errors with:

```bash
ssh -o ControlPath='~/.ssh/cm-pixel-%r@%h' -O check wsb@192.168.15.7
journalctl --user -u pixel-agents-mirror
```

Measured on Wi-Fi: 30–50 ms per hook event; changes that depend on the session file arrive within ~2 s.
Every Claude Code transcript is copied to the Pi.
