"""The motion audit's size unit H (largest extent of the first Standing frame, LOD0) for two GLBs, plus the extents and
the share of surface area per region-ish joint group (legs+tail vs upper body). Args: <glb> <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
for path in sys.argv[1:]:
    m = Model(Glb(path))
    W = m.world(m.sample('Standing', 0.0))
    posed = m.skinned_positions(W)
    pts = np.vstack([p for p, _ in posed])
    ext = pts.max(0) - pts.min(0)
    names = [m.glb.json['nodes'][j]['name'] for j in m.joints]
    area = {'legs+tail': 0.0, 'upper': 0.0}
    for prim, (p, t) in zip(m.primitives, posed):
        a = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) / 2
        if prim['skinned']:
            dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
            low = np.array([any(k in names[j] for k in ('Thigh', 'Calf', 'HorseLink', 'Foot', 'Tail', 'Pelvis')) for j in dom])
            fl = low[t].mean(1) > 0.5
            area['legs+tail'] += a[fl].sum(); area['upper'] += a[~fl].sum()
    tot = sum(area.values())
    print('H', Path(path).name, 'extent xyz', np.round(ext, 3).tolist(), 'H', round(float(ext.max()), 3),
          'area share', {k: round(v / tot, 3) for k, v in area.items()})
