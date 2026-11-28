"""Check the locked upload against the project's paint gates before starting a paid job."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def check(name):
    path = PROJECT / 'work' / name / 'upload_quality.json'
    material, = json.loads(path.read_text())[0]['materials']
    atlas = material['atlas_pct']
    spread = material['spread']
    stretch = material['stretch_p90']
    fragments = material['fragment_surface_pct']
    ok = (atlas >= 65 and stretch <= 1.5 and spread <= 1.3 and fragments <= 3
          and abs(atlas - material['uv_sum_pct']) < 0.3)
    print(name, 'GATE_OK' if ok else 'GATE_FAIL', 'atlas', atlas, 'stretch', stretch,
          'spread', spread, 'fragments', fragments)
    return ok


if __name__ == '__main__':
    sys.exit(0 if check(sys.argv[1]) else 3)
