"""Prints how a shipped map's BModel faces fill the fields a new face must set (shade, visibility, bitmap index,
texture deltas, cog fields, attribute bits, BSP node use), so appended faces look like the originals.

python3 -I face_stats.py <map.odm>
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/mm_export"))
import map_export as odm  # noqa: E402


def main():
    data = odm.parse_odm_file(Path(sys.argv[1]))["payload"]
    keys = Counter()
    fields = {}
    bsp = Counter()
    for model in data["bmodels"]:
        bsp[model["bsp_node_count"] > 0] += 1
        for face in model["faces"]:
            for key, value in face.items():
                if isinstance(value, (int, str)) and key not in ("index", "texture_name"):
                    fields.setdefault(key, Counter())[value] += 1
            keys.update(face.keys())
    print("models with BSP nodes:", dict(bsp))
    for key, counter in sorted(fields.items()):
        print(key, counter.most_common(6))


if __name__ == "__main__":
    main()
