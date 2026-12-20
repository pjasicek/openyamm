"""Top-down plan of a guild site: the native terrain tiles, the map's BModels (filled roof and floor faces), the
cell grid with its (column, row) numbers, terrain heights, and optionally a guild model placed on the site and a
proposed road.

python3 -I site_view.py <world> <map stem> <x> <y> <radius cells> <out.png> [--guild=<module>[:<variant>]]
       [--at=x,y,z,yaw] [--road=c,r;c,r;...]

The grid: cell (column c, row r) covers x (c - 64) * 512 .. + 512 and y (64 - r) * 512 .. - 512; a cell's tile is
tile_map[r * 128 + c]. Heights are the 32-unit steps of the height map's vertices.
"""
import importlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/mm_export"))
sys.path.insert(0, str(PROJECT / "tools"))
sys.path.insert(0, str(PROJECT / "models"))
import map_export as odm  # noqa: E402
import terrain_materials as terrain  # noqa: E402

CELL = 512
PIXELS = 64


def option(name):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{name}=")), None)


def main():
    world, stem = sys.argv[1], sys.argv[2]
    cx, cy, radius, out = float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), Path(sys.argv[6])
    assets = Path(option("assets") or ROOT / "assets_dev")
    terrain.ASSETS = assets
    native = odm.parse_odm_file(assets / "worlds" / world / "maps" / f"{stem}.odm")["payload"]
    tile_map, tiles = terrain.map_terrain(world, f"{stem}.odm")
    heights = np.array(native["height_map"]).reshape(128, 128) * 32
    c0, r0 = int(cx // CELL + 64) - radius, int(64 - cy // CELL) - radius - 1
    span = 2 * radius + 1
    image = Image.new("RGB", (span * PIXELS, span * PIXELS), (0, 0, 0))
    cache = {}
    for r in range(span):
        for c in range(span):
            col, row = c0 + c, r0 + r
            if not (0 <= col < 127 and 0 <= row < 127):
                continue
            name = terrain.tile_name(tiles[tile_map[row * 128 + col]])
            if name not in cache:
                path = terrain.tile_art_path(world, name)
                cache[name] = (Image.open(path).convert("RGB").resize((PIXELS, PIXELS), Image.LANCZOS)
                               if path.exists() else Image.new("RGB", (PIXELS, PIXELS), (255, 0, 255)))
            image.paste(cache[name], (c * PIXELS, r * PIXELS))
    draw = ImageDraw.Draw(image, "RGBA")
    x_min, y_max = (c0 - 64) * CELL, (64 - r0) * CELL

    def px(x, y):
        return ((x - x_min) / CELL * PIXELS, (y_max - y) / CELL * PIXELS)

    for model in native["bmodels"]:
        vertices = model["vertices"]
        for face in model["faces"]:
            points = [vertices[i] for i in face["vertex_indices"][:face["vertex_count"]]]
            if len(points) < 3:
                continue
            p = np.array([[v["x"], v["y"], v["z"]] for v in points], dtype=float)
            normal = np.cross(p[1] - p[0], p[2] - p[0])
            if abs(normal[2]) < 0.3 * (np.linalg.norm(normal) + 1e-9):
                continue
            draw.polygon([px(v["x"], v["y"]) for v in points], fill=(60, 60, 70, 150), outline=(20, 20, 20, 200))
    guild = option("guild")
    at = option("at")
    if guild and at:
        module_name, _, variant = guild.partition(":")
        module = importlib.import_module(module_name)
        x, y, z, yaw = (float(v) for v in at.split(","))
        for model in module.build(**({"variant": variant} if variant else {})):
            placed = model.placed(x, y, z, yaw)
            for face in placed.faces:
                p = np.asarray(face["points"])
                normal = np.cross(p[1] - p[0], p[2] - p[0])
                colour = (200, 60, 255, 90) if abs(normal[2]) > 0.3 * np.linalg.norm(normal) else None
                draw.polygon([px(q[0], q[1]) for q in p], fill=colour, outline=(230, 120, 255, 255))
                if face["event"] and model.name == "arcane_guild":
                    mid = p.mean(axis=0)
                    draw.ellipse([px(mid[0], mid[1])[0] - 6, px(mid[0], mid[1])[1] - 6,
                                  px(mid[0], mid[1])[0] + 6, px(mid[0], mid[1])[1] + 6], fill=(255, 255, 0, 255))
    road = option("road")
    if road:
        for pair in road.split(";"):
            col, row = (int(v) for v in pair.split(","))
            c, r = col - c0, row - r0
            draw.rectangle([c * PIXELS + 4, r * PIXELS + 4, (c + 1) * PIXELS - 4, (r + 1) * PIXELS - 4],
                           outline=(255, 200, 0, 255), width=3)
    for r in range(span + 1):
        draw.line([(0, r * PIXELS), (span * PIXELS, r * PIXELS)], fill=(0, 0, 0, 70))
        draw.line([(r * PIXELS, 0), (r * PIXELS, span * PIXELS)], fill=(0, 0, 0, 70))
    for r in range(span):
        for c in range(span):
            col, row = c0 + c, r0 + r
            if 0 <= col < 128 and 0 <= row < 128:
                draw.text((c * PIXELS + 2, r * PIXELS + 1), f"{col},{row}", fill=(255, 255, 255, 230))
                draw.text((c * PIXELS - 8 if c else 0, r * PIXELS - 10 if r else 0), str(int(heights[row, col])),
                          fill=(255, 255, 120, 200))
    image.save(out)
    print(f"cells {c0}..{c0 + span - 1} x {r0}..{r0 + span - 1}; x {x_min}..{x_min + span * CELL}, "
          f"y {y_max - span * CELL}..{y_max}")


if __name__ == "__main__":
    main()
