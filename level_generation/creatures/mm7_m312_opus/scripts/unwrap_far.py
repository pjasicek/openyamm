"""lod_repair_claude/scripts/unwrap_lods.py (same arguments), but the far head map serves the eyes: at LOD3 the head gets 256 px instead of 128, and in LOD2 and LOD3 the eyeballs are laid out EYE times larger than
their surface. By their share of the surface both eyes had 33 texels at LOD3, and iris and pupil averaged to a pale grey: blank eyes in all nine looks."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import unwrap_lods as u, transfer_far as far
EYE, HEAD3 = 3., 256
u.main(); doc, binary = u.read_glb(Path(sys.argv[1])); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n); ids = doc['meshes'][node['mesh']]['extras']['openyamm_lods']
for level in (2, 3):
    out = Path(sys.argv[3]) / f'lod{level}.npz'; a = dict(np.load(out))
    for i, p in enumerate(doc['meshes'][ids[level - 1]]['primitives']):
        x = u.floats(doc, binary, p['attributes']['POSITION']).astype('f4').copy(); f = u.source_faces(doc, binary, p); lab = far.base[far.tree.query(x[f].mean(1))[1]]; part = far.part_of(x[f].astype(float)); eye = part == far.ids['Eyes']
        if not eye.any(): continue
        size = HEAD3 if level == 3 else int(a[f'p{i}_size']); y = x[f].reshape(-1, 3).copy(); g = np.arange(len(y)).reshape(-1, 3)      # corners of their own: skin that shares a place with an eye vertex keeps it
        for s in (-1, 1):
            m = eye & (np.sign(x[f].mean(1)[:, 0]) == s); k = g[m].ravel(); c = y[k].mean(0); y[k] = c + (y[k] - c) * EYE + [0, 0, .5]      # away from the head: no shared points
        a[f'p{i}_size'] = size; a[f'p{i}_uv'] = u.unwrap(y, g, size); q = a[f'p{i}_uv'][eye] * size; ar = lambda q: .5 * np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum(); print('EYES lod', level, 'triangles', int(eye.sum()), 'texels', round(float(ar(q))), 'of', size, 'px map, used', round(float(ar(a[f'p{i}_uv'] * size) / size ** 2), 2))
    np.savez(out, **a)
