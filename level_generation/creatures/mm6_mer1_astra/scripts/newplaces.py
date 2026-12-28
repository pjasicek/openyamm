"""After small moves of points with the same triangles: the frozen UV sets get the new places (work/uv2/*.npz: v only)."""
import json, numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; parts = json.loads((P / 'work/mesh.json').read_text())[1]; HEAD = ['Face', 'Crop', 'Cap', 'LEye', 'REye']
for key in ('Head', 'Body'):
    q = dict(np.load(P / f'work/uv2/{key}.npz')); V, F, o = [], [], 0
    for k, v, f, *_ in parts[:-1]:
        if (k in HEAD) == (key == 'Head'): V.append(np.array(v, float) / 1000); F.append(np.array(f, int) + o); o += len(v)
    V, F = np.vstack(V), np.vstack(F); assert np.array_equal(F, q['f']), key; print(key, 'moved at most mm', (np.linalg.norm(V - q['v'], axis=1).max() * 1000).round(1)); q['v'] = V.astype(q['v'].dtype); np.savez(P / f'work/uv2/{key}.npz', **q)
