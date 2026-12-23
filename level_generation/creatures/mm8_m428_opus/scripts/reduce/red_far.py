"""red_far.py: scripts/build_far.py with the budgets of a JSON file (env RED: FAR {part: [LOD2, LOD3, border, front]}, GRID, CLOTH, COLS, INSIDE overrides, back). Same arguments as build_lods.py."""
import json, os, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); import types, numpy as np
t = (P / 'scripts/build_far.py').read_text(); a = 'if n in INSIDE[lv - 1]: out.append(q[:, ::-1])'; assert a in t      # "back": of these parts only the inside of the rear half (z below the number, metres), which is what one sees through the lacing
f = types.ModuleType('build_far'); f.__file__ = str(P / 'scripts/build_far.py'); f.REAR = {}; sys.modules['build_far'] = f; exec(compile(t.replace(a, 'if n in INSIDE[lv - 1]: out.append((q[points[q].mean(1)[:, 2] < REAR[n]] if n in REAR else q)[:, ::-1])'), f.__file__, 'exec'), f.__dict__)
def deep(x): return tuple(deep(y) for y in x) if isinstance(x, list) and any(isinstance(y, list) for y in x) else x
c = json.loads(Path(os.environ['RED']).read_text())
for k in ('GRID', 'CLOTH', 'COLS'): getattr(f, k).update({n: deep(v) for n, v in c.get(k, {}).items()})
for n, v in c.get('FAR', {}).items():
    for m in ([n] if n in f.FAR else [n + '.L', n + '.R'] if n + '.L' in f.FAR else [x for x in f.FAR if x.startswith(n)]): f.FAR[m] = tuple(v) + f.FAR[m][len(v):]
if 'INSIDE' in c: f.INSIDE = deep(c['INSIDE'])
f.REAR.update(c.get('back', {}))
if __name__ == '__main__': f.b.collapse = f.collapse; f.b.subset_primitive = f.own_normals; f.b.main()
