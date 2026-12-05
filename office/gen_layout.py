#!/usr/bin/env python3
"""Generate ~/.pixel-agents/layout.json: one room per project + a lounge,
placed at random positions on a 2D grid (never in a straight line), joined by
corridors. Also maps every agent directory to its project's room (inactive
projects -> Lounge) in ~/.pixel-agents/config.json.

Usage: python3 ~/.pixel-agents/gen_layout.py [seed]
Then restart Pixel Agents (and clear seats in standalone-state.json).
"""
import json, os, random, sys

HOME = os.path.expanduser("~/.pixel-agents")
ASSETS = os.path.expanduser("~/.local/share/pixel-agents-local/node_modules/pixel-agents/dist/assets")

# Room interiors use local coords: row 0 = wall decorations, row 1 = top wall,
# rows 2..11 = floor, row 12 = bottom wall; cols 0 and w-1 = side walls.
DESIGNS = {
    "executive": (10, 7, 40, [("HANGING_PLANT", 1, 0), ("LARGE_PAINTING", 2, 0), ("WHITEBOARD", 5, 0), ("CLOCK", 7, 0), ("HANGING_PLANT", 8, 0),
                  ("DESK_FRONT", 4, 3), ("PC_FRONT_ON_1", 5, 3), ("CUSHIONED_BENCH", 5, 5), ("SOFA_SIDE", 2, 8), ("COFFEE_TABLE", 3, 8),
                  ("SOFA_SIDE:left", 5, 8), ("LARGE_PLANT", 7, 8), ("PLANT", 1, 3)]),
    "factory": (10, 1, 25, [("WHITEBOARD", 2, 0), ("CLOCK", 4, 0), ("WHITEBOARD", 6, 0),
                ("DESK_FRONT", 1, 3), ("PC_FRONT_ON_2", 2, 3), ("CUSHIONED_BENCH", 2, 5), ("DESK_FRONT", 5, 3), ("PC_FRONT_ON_2", 6, 3), ("CUSHIONED_BENCH", 6, 5),
                ("DESK_FRONT", 1, 7), ("PC_FRONT_ON_3", 2, 7), ("CUSHIONED_BENCH", 2, 9), ("DESK_FRONT", 5, 7), ("PC_FRONT_ON_3", 6, 7), ("CUSHIONED_BENCH", 6, 9),
                ("PLANT_2", 8, 2)]),
    "studio": (10, 9, 200, [("SMALL_PAINTING", 2, 0), ("SMALL_PAINTING_2", 4, 0), ("LARGE_PAINTING", 6, 0),
               ("TABLE_FRONT", 3, 4), ("WOODEN_CHAIR_SIDE", 2, 4), ("WOODEN_CHAIR_SIDE", 2, 6), ("WOODEN_CHAIR_SIDE:left", 6, 4), ("WOODEN_CHAIR_SIDE:left", 6, 6),
               ("CACTUS", 1, 9), ("CACTUS", 8, 9), ("WOODEN_BENCH", 4, 10), ("WOODEN_BENCH", 5, 10)]),
    "library": (10, 7, 280, [("DOUBLE_BOOKSHELF", 1, 0), ("DOUBLE_BOOKSHELF", 3, 0), ("DOUBLE_BOOKSHELF", 5, 0), ("DOUBLE_BOOKSHELF", 7, 0),
                ("SMALL_TABLE_FRONT", 2, 5), ("CUSHIONED_CHAIR_SIDE", 1, 5), ("PC_SIDE", 2, 5), ("SMALL_TABLE_FRONT", 6, 5), ("CUSHIONED_CHAIR_SIDE:left", 8, 5),
                ("PLANT_2", 1, 9), ("PLANT_2", 8, 9), ("CUSHIONED_BENCH", 4, 9), ("CUSHIONED_BENCH", 5, 9)]),
    "warroom": (10, 1, 140, [("WHITEBOARD", 1, 0), ("WHITEBOARD", 3, 0), ("WHITEBOARD", 5, 0), ("WHITEBOARD", 7, 0),
                ("DESK_SIDE", 2, 3), ("PC_SIDE", 2, 3), ("WOODEN_CHAIR_SIDE:left", 3, 4), ("DESK_SIDE", 7, 3), ("PC_SIDE:left", 7, 3), ("WOODEN_CHAIR_SIDE", 6, 4),
                ("SMALL_TABLE_SIDE", 5, 8), ("WOODEN_BENCH", 4, 9), ("WOODEN_BENCH", 6, 9)]),
    "lounge": (14, 9, 0, [("HANGING_PLANT", 1, 0), ("LARGE_PAINTING", 3, 0), ("SMALL_PAINTING", 6, 0), ("LARGE_PAINTING", 8, 0), ("CLOCK", 11, 0),
               ("SOFA_FRONT", 3, 3), ("SOFA_SIDE", 2, 4), ("COFFEE_TABLE", 3, 4), ("SOFA_SIDE:left", 5, 4), ("SOFA_BACK", 3, 6),
               ("SOFA_FRONT", 8, 3), ("SOFA_SIDE", 7, 4), ("COFFEE_TABLE", 8, 4), ("SOFA_SIDE:left", 10, 4), ("SOFA_BACK", 8, 6),
               ("SOFA_FRONT", 3, 8), ("SOFA_SIDE", 2, 9), ("COFFEE_TABLE", 3, 9), ("SOFA_SIDE:left", 5, 9), ("SOFA_BACK", 3, 11),
               ("SOFA_FRONT", 8, 8), ("SOFA_SIDE", 7, 9), ("COFFEE_TABLE", 8, 9), ("SOFA_SIDE:left", 10, 9), ("SOFA_BACK", 8, 11),
               ("SMALL_TABLE_FRONT", 11, 2), ("COFFEE", 11, 2), ("LARGE_PLANT", 11, 8)]),
}
SURFACE = {"COFFEE", "PC_FRONT_ON_1", "PC_FRONT_ON_2", "PC_FRONT_ON_3", "PC_SIDE", "PC_FRONT_OFF", "PC_BACK"}
RH = 13  # room height incl. decoration row and both walls
VOID, WALL, CORRIDOR = 255, 0, 1


def footprints():
    fp = {}
    for d in os.listdir(f"{ASSETS}/furniture"):
        def walk(x):
            if x.get("type") == "asset":
                fp[x["id"]] = (x["footprintW"], x["footprintH"])
            for y in x.get("members", []):
                walk(y)
        walk(json.load(open(f"{ASSETS}/furniture/{d}/manifest.json")))
    return fp


def main():
    spec = json.load(open(f"{HOME}/projects.json"))
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else spec.get("seed")
    rnd = random.Random(seed)
    fp = footprints()
    allrooms = [(p["name"], p["color"], p["design"]) for p in spec["projects"]] + [("Lounge", "#95a5a6", "lounge")]
    center = next(r for r in allrooms if r[0] == spec.get("center", "Maestro"))
    others = [r for r in allrooms if r is not center]
    rnd.shuffle(others)
    ntop = max(len(others) - 2, 0) if len(others) > 2 else (1 if len(others) == 2 else 0)   # middle keeps the centre room + up to 2 neighbours
    top = others[:ntop]; rest = others[ntop:]
    nleft = len(rest) // 2 + (len(rest) % 2 if rnd.random() < 0.5 else 0)
    mid = rest[:nleft] + [center] + rest[nleft:]
    STAG, TIER_GAP = 3, 7
    TH = RH + STAG
    W = 4 * (sum(DESIGNS[r[2]][0] for r in allrooms) + 8 * len(allrooms)) + 10
    H = 2 * (TH + TIER_GAP) + 4
    tiles = [VOID] * (W * H); colors = [None] * (W * H); area = [None] * (W * H); furn = []
    wallc = {"h": 28, "s": 55, "b": -25, "c": 10}   # warm oak trim
    hallc = {"h": 32, "s": 45, "b": 5, "c": 0}       # wooden hallway floor
    oak = {"h": 30, "s": 55, "b": 0, "c": 0}
    HALL, STAIRS, THR_V, THR_H, STAIRS_L, STAIRS_R = 7, 10, 11, 12, 13, 14

    def put(x, y, t, c=None, a=None):
        i = y * W + x
        tiles[i] = t; colors[i] = c; area[i] = a

    def get(x, y):
        return tiles[y * W + x]

    def build_room(room, x, y0):
        name, color, design = room
        w, ft, hue, items = DESIGNS[design]
        fc = {"h": hue, "s": 30, "b": 0, "c": 0}
        for yy in range(1, RH):
            for xx in range(w):
                if yy in (1, RH - 1) or xx in (0, w - 1):
                    put(x + xx, y0 + yy, WALL, dict(wallc))
                else:
                    put(x + xx, y0 + yy, ft, dict(fc), name)
        occ = set()
        for t, cx, cy in items:
            base = t.split(":")[0]; fw, fh = fp.get(base, (1, 1))
            cells_ = {(cx + a, cy + b) for a in range(fw) for b in range(fh)}
            if base not in SURFACE:
                if occ & cells_:
                    raise SystemExit(f"overlap in {name}: {t} at {cx},{cy}")
                occ |= cells_
            furn.append({"uid": f"f-{design}-{len(furn)}", "type": t, "col": x + cx, "row": y0 + cy})
        return {"name": name, "x": x, "y": y0, "w": w, "occ": occ}

    def hallway(a, b, length_min=2):
        lo = max(a["y"], b["y"]) + 3; hi = min(a["y"], b["y"]) + RH - 3
        rows = [r for r in range(lo, hi) if all((a["w"] - 2, r + k - a["y"]) not in a["occ"] and (1, r + k - b["y"]) not in b["occ"] for k in (0, 1))]
        if not rows:
            raise SystemExit(f"no hallway row between {a['name']} and {b['name']}")
        r0 = rnd.choice(rows)
        for xx in range(a["x"] + a["w"] - 1, b["x"] + 1):
            if get(xx, r0 - 1) == VOID: put(xx, r0 - 1, WALL, dict(wallc))
            if get(xx, r0 + 2) == VOID: put(xx, r0 + 2, WALL, dict(wallc))
            edge = xx in (a["x"] + a["w"] - 1, b["x"])
            for yy in (r0, r0 + 1):
                put(xx, yy, THR_V if edge else HALL, dict(oak if edge else hallc))
        return (a["x"] + a["w"], b["x"] - 1, r0)   # inner hallway x-range and first floor row

    # middle tier: centre room exactly on the map centre, others to its left and right
    CX = W // 2
    ymid = 1 + TH + TIER_GAP
    widths = [DESIGNS[r[2]][0] for r in mid]
    gaps = [rnd.randint(2, 4) for _ in mid]
    stair_gap = rnd.randrange(len(mid) - 1) if len(mid) > 1 else None
    if stair_gap is not None:
        gaps[stair_gap] = 8   # the hallway that receives the staircase is longer
    xs = []; x = 0
    for w, g in zip(widths, gaps):
        xs.append(x); x += w + g
    ci = mid.index(center); shift = CX - (xs[ci] + widths[ci] // 2)
    placed = []
    for room, rx in zip(mid, xs):
        y0 = ymid + (STAG // 2 if room is center else rnd.randint(0, STAG))
        placed.append(build_room(room, rx + shift, y0))
    halls = [hallway(a, b) for a, b in zip(placed, placed[1:])]

    # top tier, joined to the middle tier by ONE staircase that lands in a hallway (no room wall is cut)
    if top and halls:
        hx0, hx1, hr0 = halls[stair_gap]
        sx = hx0 + (hx1 - hx0 + 1 - 4) // 2          # 4-wide flight centred in the hallway
        tw = [DESIGNS[r[2]][0] for r in top]
        anchor = rnd.randrange(len(top))
        aw = tw[anchor]
        ax = sx - rnd.randint(1, aw - 5)               # the stairs leave the anchor room's bottom wall
        txs = [0]
        for w in tw[:-1]:
            txs.append(txs[-1] + w + rnd.randint(2, 4))
        tshift = ax - txs[anchor]
        tplaced = [build_room(room, txs[i] + tshift, 1 + rnd.randint(0, STAG)) for i, room in enumerate(top)]
        for a, b in zip(tplaced, tplaced[1:]):
            hallway(a, b)
        a = tplaced[anchor]
        blocked = {(c, RH - 2) for c in range(a["w"])} & a["occ"]
        if any((sx - a["x"] + k, RH - 2) in a["occ"] for k in range(4)):
            raise SystemExit("furniture in front of the staircase")
        y1, y2 = a["y"] + RH - 1, hr0 - 1
        for yy in range(y1, y2 + 1):
            for k in range(4):
                t = THR_H if yy in (y1, y2) else (STAIRS_L if k == 0 else STAIRS_R if k == 3 else STAIRS)
                put(sx + k, yy, t, dict(oak))
            for side in (sx - 1, sx + 4):
                if get(side, yy) == VOID:
                    put(side, yy, WALL, dict(wallc))
    # centre of the centre room in half-tile units (walls included): x..x+w-1, rows y+1..y+RH-1
    c2x = 2 * placed[ci]["x"] + placed[ci]["w"] - 1
    c2y = 2 * (placed[ci]["y"] + 1) + (RH - 1) - 1
    # crop symmetrically around the centre room, so it stays in the middle of the map
    used = [(i % W, i // W) for i, t in enumerate(tiles) if t != VOID]
    # half-extent (in half tiles) that covers everything, centred exactly on the centre room
    ex = max(max(abs(2 * x + 1 - c2x) for x, _ in used), 1) + 2
    ey = max(max(abs(2 * y + 1 - c2y) for _, y in used), 1) + 2
    nW = (ex + 1) // 2 * 2 + (c2x % 2 == 0)   # parity so the map centre lands on the room centre
    nH = (ey + 1) // 2 * 2 + (c2y % 2 == 0)
    minx = (c2x + 1 - nW) // 2
    miny = (c2y + 1 - nH) // 2
    def crop(arr, fill):
        out = []
        for y in range(nH):
            for x in range(nW):
                sx, sy = x + minx, y + miny
                out.append(arr[sy * W + sx] if 0 <= sx < W and 0 <= sy < H else fill)
        return out
    tiles, colors, area = crop(tiles, VOID), crop(colors, None), crop(area, None)
    for f in furn:
        f["col"] -= minx; f["row"] -= miny
    W, H = nW, nH
    layout = {"version": 1, "cols": W, "rows": H, "layoutRevision": rnd.randint(3, 10**6), "tiles": tiles, "tileColors": colors,
              "furniture": furn, "pets": [], "areas": [{"label": r[0], "color": r[1]} for r in allrooms], "areaTiles": area}
    json.dump(layout, open(f"{HOME}/layout.json", "w"))

    cfg = json.load(open(f"{HOME}/config.json"))
    mapping = {}
    for d in cfg.get("directories", []):
        target = "Lounge"
        for p in spec["projects"]:
            if any(m in d["path"] for m in p["match"]):
                target = p["name"] if p["active"] else "Lounge"
                break
        mapping[d["name"]] = [target]; mapping[d["path"]] = [target]; d["areas"] = [target]
    cfg["standalone"]["areaMappings"] = mapping
    cfg["standalone"]["showAreas"] = True
    json.dump(cfg, open(f"{HOME}/config.json", "w"), indent=2, ensure_ascii=False)

    state = f"{HOME}/standalone-state.json"
    if os.path.exists(state):
        s = json.load(open(state))
        s["seats"] = {} if isinstance(s.get("seats"), dict) else []
        for a in s.get("agents", []):
            a.pop("seatId", None)
        json.dump(s, open(state, "w"))
    print(f"layout {W}x{H}, {len(allrooms)} rooms in tiers, centre room in the middle (seed {seed}), {len(furn)} furniture items")


if __name__ == "__main__":
    main()
