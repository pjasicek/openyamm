"""pr_view.py <glb> <variant> <cx,cy,cz> <extent> <out png> [extra glb prim filter]: textured LOD0 views (front,
quarter, right, back) of every primitive the variant draws (first texture of each)."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/claude-1000/s/074003788723/scratchpad/f4')
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/scripts')
from glb import Glb
from soft_render import render_tex
g = Glb(sys.argv[1]); d = g.doc
vi = int(sys.argv[2]); c = np.array([float(x) for x in sys.argv[3].split(',')]); ext = float(sys.argv[4])
views = [(0, 0, -1), (-0.7, -0.15, -0.7), (-1, 0, 0), (0, 0, 1)]
imgs = []
for v in views:
    v = np.array(v, float) / np.linalg.norm(v)
    # draw each primitive with its own texture, composite by depth: simple approach, draw all into one with tex atlas per prim
    layers = []
    for pr in d['meshes'][0]['primitives']:
        maps = pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings')
        mi = next(m['material'] for m in maps if vi in m['variants']) if maps else pr['material']
        mat = d['materials'][mi]
        if mat.get('alphaMode') == 'MASK':
            continue
        P = g.accessor(pr['attributes']['POSITION']); T = g.accessor(pr['indices']).reshape(-1, 3)
        UV = g.accessor(pr['attributes']['TEXCOORD_0'])
        tex = np.asarray(g.image(d['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']).convert('RGB'))
        layers.append((P, T, UV, tex))
    # merge: put every texture side by side in one atlas
    H = max(t.shape[0] for *_, t in layers); Wt = sum(t.shape[1] for *_, t in layers)
    atlas = np.zeros((H, Wt, 3), np.uint8); x = 0; Ps, Ts, UVs = [], [], []; off = 0
    for P, T, UV, t in layers:
        atlas[:t.shape[0], x:x + t.shape[1]] = t
        uv = UV.copy().astype(float); uv[:, 0] = (uv[:, 0] * t.shape[1] + x) / Wt; uv[:, 1] = uv[:, 1] * t.shape[0] / H
        Ps.append(P); Ts.append(T + off); UVs.append(uv); off += len(P); x += t.shape[1]
    imgs.append(render_tex(np.vstack(Ps), np.vstack(Ts), np.vstack(UVs), atlas, c, ext, v, (0, 1, 0), 420))
Image.fromarray(np.concatenate(imgs, 1)).save(sys.argv[5])
