#!/usr/bin/env python3
"""Lane L1: list a GLB's nodes, meshes (primitives, materials, vertex counts) and materials.

    l1_glb_info.py <file.glb>
"""
import json
import struct
import sys

with open(sys.argv[1], "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<II", f.read(8))
    g = json.loads(f.read(n))
print("materials:", [m.get("name") for m in g.get("materials", [])])
for i, m in enumerate(g.get("meshes", [])):
    prims = [(p.get("material"), g["accessors"][p["attributes"]["POSITION"]]["count"]) for p in m["primitives"]]
    print("mesh", i, m.get("name"), prims)
print("nodes with mesh:", [(nd.get("name"), nd["mesh"]) for nd in g["nodes"] if "mesh" in nd])
print("skins:", len(g.get("skins", [])), "animations:", [a.get("name") for a in g.get("animations", [])][:30])
