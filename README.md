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
