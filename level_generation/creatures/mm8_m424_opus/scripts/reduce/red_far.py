"""red_far.py: scripts/build_far.py with the budgets of a JSON file (env RED: {"B": {part: [LOD2, LOD3, border weight]}, "drop": {"2": [...], "3": [...]}}). Same arguments as build_lods.py."""
import json, os, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); import numpy as np, build_far as f
cfg = json.loads(Path(os.environ['RED']).read_text()); f.B.update({k: tuple(v) for k, v in cfg.get('B', {}).items()}); plain = f.kept
def kept(*a):
    x, y = plain(*a); print('KEPT %d -> %d area %.2f extent %.2f%s' % (len(a[1]), len(a[2]), x, y, ' LOW' if x < .6 or y < .75 else '')); return max(x, .6), max(y, .75)      # reported, not refused: the pictures decide
f.kept = kept
if __name__ == '__main__':
    f.b.collapse = f.collapse; f.b.main(); f.smooth(sys.argv[3], sys.argv[2])
