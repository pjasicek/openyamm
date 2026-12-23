"""red_lods.py -- <lod0.glb> <out.glb>: scripts/lods.py with the budgets, tube rows and columns of env RED ("2": {group: triangles}, "3": {...}, "tube": {"2": [[part, row], ...]}, "cols": {"2": n}). Blender."""
import json, os, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; c = json.loads(Path(os.environ['RED']).read_text()); s = (P / 'scripts/lods.py').read_text().replace('Path(__file__)', f"Path({str(P / 'scripts/lods.py')!r})"); a = 'MOUTH = 1.5325;'; assert s.count(a) == 1
s = s.replace(a, f"[BUDGET[k].update(v) for k, v in {({int(k): c[k] for k in '23' if k in c})!r}.items()]; " + a); b = "CREASE = (('Trim', 0)"; assert s.count(b) == 1
s = s.replace(b, f"TUBE.update({({int(k): [tuple(x) for x in v] for k, v in c.get('tube', {}).items()})!r}); COLS.update({({int(k): v for k, v in c.get('cols', {}).items()})!r}); " + b); exec(compile(s, 'lods.py', 'exec'), dict(__name__='__main__'))
