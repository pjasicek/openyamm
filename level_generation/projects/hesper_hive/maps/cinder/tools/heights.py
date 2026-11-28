#!/usr/bin/env python3
"""Write maps/cinder/heights.json: the built map's ground heights by node (map units), from `oymap export`.

gen.py reads it to stand the scripted summons (meteor sites, imp vents) on the land. Run after a build:
    python3 tools/heights.py <built hh_cinder.odm>
Two passes settle it: the summon points do not change the land.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[4]


def main():
    odm = Path(sys.argv[1]).resolve()
    studio = REPO / 'openyamm-studio/build-hesper/oymap'
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'export.json'
        subprocess.run([studio, 'export', odm, '--out', out], check=True, capture_output=True)
        terrain = json.loads(out.read_text())['map']['terrain']
    width = terrain['width']
    scale = terrain['height_scale']
    flat = terrain['height_map']
    heights = [[flat[j * width + i] * scale for i in range(width)] for j in range(terrain['height'])]
    (HERE / 'heights.json').write_text(json.dumps({'source': str(odm.relative_to(REPO)), 'heights': heights}))
    print(f'wrote {HERE / "heights.json"} ({width} x {terrain["height"]})')


if __name__ == '__main__':
    main()
