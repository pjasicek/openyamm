"""Prints the tile names of a block of cells (columns c0..c1, rows r0..r1) of a map, one row per line.

python3 -I tile_names.py <world> <map stem> <c0> <c1> <r0> <r1> [--assets=<root>]
"""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import terrain_materials as terrain  # noqa: E402


def main():
    world, stem = sys.argv[1], sys.argv[2]
    c0, c1, r0, r1 = (int(v) for v in sys.argv[3:7])
    assets = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--assets=")), None)
    if assets:
        terrain.ASSETS = Path(assets)
    tile_map, tiles = terrain.map_terrain(world, f"{stem}.odm")
    print("      " + "".join(f"{c:>11}" for c in range(c0, c1 + 1)))
    for r in range(r0, r1 + 1):
        names = [f"{terrain.tile_name(tiles[tile_map[r * 128 + c]])}/{tile_map[r * 128 + c]}" for c in
                 range(c0, c1 + 1)]
        print(f"{r:>5} " + "".join(f"{n:>11}" for n in names))


if __name__ == "__main__":
    main()
