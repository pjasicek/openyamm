"""T2R face graft, donor choice without Blender: the head-weighted LOD0 triangles of each candidate GLB, textured,
front / three-quarter / side, bind pose, one sheet.
Usage: face_donor_np.py <out png> <glb> [...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import softrender as sr  # noqa: E402

HEADS = ('b_head', 'head', 'mixamorig:head')


def load_lod0(path):
    g = Glb(path)
    d = g.doc
    pr = d['meshes'][0]['primitives'][0]
    at = pr['attributes']
    V = g.accessor(at['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    UV = g.accessor(at['TEXCOORD_0']).astype(float)
    jn = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    hw = np.zeros(len(V))
    for js, ws in (('JOINTS_0', 'WEIGHTS_0'), ('JOINTS_1', 'WEIGHTS_1')):
        if js in at:
            J = g.accessor(at[js]).astype(int)
            Wt = g.accessor(at[ws]).astype(float)
            if Wt.max() > 1.5:
                Wt = Wt / (255.0 if Wt.max() <= 255 else 65535.0)
            hidx = [i for i, n in enumerate(jn) if n.lower() in HEADS]
            hw += np.where(np.isin(J, hidx), Wt, 0).sum(1)
    mat = d['materials'][pr['material']]
    tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
    img = np.asarray(g.image(d['textures'][tex]['source']).convert('RGB')).astype(float) / 255.0
    return V, T, UV, hw, img


if __name__ == '__main__':
    out = sys.argv[1]
    rows = []
    for path in sys.argv[2:]:
        V, T, UV, hw, img = load_lod0(path)
        sel = T[(hw[T] > 0.5).all(1)]
        if not len(sel):
            print(Path(path).name, 'no head-weighted triangles (other bone names)')
            continue
        P = V[np.unique(sel)]
        lo, hi = P.min(0), P.max(0)
        c = (lo + hi) / 2
        span = max(hi - lo) * 1.3
        tiles = []
        for yaw in (0, 35, 90):
            im, _ = sr.render(V, sel, yaw, c, span, 300, uv=UV, image=img)
            tiles.append(Image.fromarray(sr.to_u8(im)))
        row = Image.new('RGB', (900, 320), (20, 20, 20))
        for k, t in enumerate(tiles):
            row.paste(t, (k * 300, 20))
        ImageDraw.Draw(row).text((5, 3), f'{Path(path).name}: head tris {len(sel)} box {np.round(hi - lo, 3)}',
                                 fill=(255, 255, 255))
        rows.append(row)
        print(Path(path).name, 'head tris', len(sel), 'size', np.round(hi - lo, 3), 'centre', np.round(c, 3))
    sheet = Image.new('RGB', (900 * 2, 320 * ((len(rows) + 1) // 2)), (0, 0, 0))
    for i, r in enumerate(rows):
        sheet.paste(r, ((i % 2) * 900, (i // 2) * 320))
    sheet.save(out)
    print('wrote', out)
