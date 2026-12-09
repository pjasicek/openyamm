"""Lists a map's decorations (scene entities) within a radius of a point, nearest first.

python3 -I near_entities.py <world> <map stem> <x> <y> <radius>
"""
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]


def main():
    world, stem = sys.argv[1], sys.argv[2]
    x, y, radius = (float(v) for v in sys.argv[3:6])
    scene = yaml.load((ROOT / "assets_dev/worlds" / world / "maps" / f"{stem}.scene.yml").read_text(),
                      Loader=yaml.CSafeLoader)
    rows = []
    for record in scene["entities"]:
        position = record["position"]
        distance = math.hypot(position["x"] - x, position["y"] - y)
        if distance <= radius:
            rows.append((distance, record["entity_index"], record["name"], position))
    for distance, index, name, position in sorted(rows):
        print(f"{distance:7.0f}  entity {index:4}  {name:12}  {position['x']}, {position['y']}, {position['z']}")


if __name__ == "__main__":
    main()
