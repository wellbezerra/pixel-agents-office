#!/usr/bin/env python3
"""Apply the Pixel Agents office patches to an unmodified pixel-agents@1.6.0 dist/cli.js.

Usage: apply_patches.py <path-to-pixel-agents-package>
Refuses to touch a file whose SHA-256 is not the one the patches were made against.
"""
import hashlib, json, os, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pkg = sys.argv[1]
cli = os.path.join(pkg, "dist", "cli.js")
src = open(cli, encoding="utf-8").read()
expected = open(os.path.join(root, "patches", "cli-1.6.0.sha256")).read().strip()
if hashlib.sha256(src.encode("utf-8")).hexdigest() != expected:
    sys.exit("dist/cli.js is not the pristine pixel-agents 1.6.0 build; refusing to patch")
for old, new in json.load(open(os.path.join(root, "patches", "cli-1.6.0.json"), encoding="utf-8")):
    if src.count(old) != 1:
        sys.exit("patch context not found exactly once; aborting")
    src = src.replace(old, new)
open(cli, "w", encoding="utf-8").write(src)
print("patched", cli)
