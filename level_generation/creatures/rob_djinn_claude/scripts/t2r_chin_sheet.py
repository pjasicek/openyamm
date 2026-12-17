"""T2R goatee split review sheet (chin_A_vs_BC.png), outside Blender.
  prep <glb> <meta npz> <out json>: goatee and cap face centroids of LOD0 (Blender axes: x, -z, y) and a flat skin
      colour for tier A's cap (mean base colour of A's light head faces within 2 cm of the cap), for
      t2r_chin_render.py;
  compose <tile dir> <out png>: the rendered tiles in one labelled sheet.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

ROWS = [('a_clay', 'A (Corrupted, female): goatee hidden, chin cap, clay'),
        ('a_tex', 'A: goatee hidden, base A texture (cap flat skin tone: its placeholder UVs point at beard texels)'),
        ('bc_clay', 'B/C: goatee on (dark clay), cap painted RED: any red = cap showing'),
        ('b_tex', 'B (Withered): goatee on, base B texture'),
        ('c_tex', 'C (Fallen): goatee on, base C texture')]
COLS = [('front', 'front'), ('quarter', 'three-quarter'), ('profile', 'profile'), ('close', 'close-up (chin, from below)'),
        ('game', 'game distance (8 m, 60 deg, 1080p; 1:1 px)')]


def prep(glb, meta, out):
    g = Glb(glb)
    doc = g.doc
    pr = doc['meshes'][0]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    uv = g.accessor(pr['attributes']['TEXCOORD_0']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    m = np.load(meta)
    G = m['lod0_G']
    c0 = int(m['lod0_cap_face_start'])
    cen = pos[tri].mean(1)

    def bl(p):
        return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).round(6).tolist()
    mat = doc['materials'][pr['material']]
    im = np.asarray(g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                    .convert('RGB')).astype(float)
    capc = cen[c0:]
    near = np.nonzero(np.min(np.linalg.norm(cen[:, None] - capc[None], axis=2), 1) < 0.02)[0]
    near = near[(near < c0) & ~np.isin(near, G)]
    c = uv[tri[near]].mean(1)
    col = im[np.clip((c[:, 1] % 1 * im.shape[0]).astype(int), 0, im.shape[0] - 1),
             np.clip((c[:, 0] % 1 * im.shape[1]).astype(int), 0, im.shape[1] - 1)]
    light = col[col @ np.array([0.299, 0.587, 0.114]) > 80]
    skin = (np.median(light, 0) / 255).tolist() if len(light) else [0.4, 0.5, 0.65]
    data = {'goatee': bl(cen[G]), 'cap': bl(capc), 'skin_srgb': skin,
            'chin_centre': bl(capc.mean(0)[None])[0], 'head_centre': bl(np.array([[0.0, 1.85, 0.05]]))[0]}
    Path(out).write_text(json.dumps(data))
    print('goatee', len(G), 'cap', len(capc), 'skin', skin)


def compose(tiles, out):
    from PIL import Image, ImageDraw
    T = 380
    head = 26
    label_w = 0
    sheet = Image.new('RGB', (T * len(COLS), head + (T + head) * len(ROWS)), (34, 34, 38))
    dr = ImageDraw.Draw(sheet)
    for j, (ck, cl) in enumerate(COLS):
        dr.text((j * T + 8, 6), cl, fill=(230, 230, 230))
    for i, (rk, rl) in enumerate(ROWS):
        y = head + i * (T + head)
        dr.text((8, y + 6), rl, fill=(255, 210, 120))
        for j, (ck, _) in enumerate(COLS):
            p = Path(tiles) / f'{rk}_{ck}.png'
            if p.exists():
                im = Image.open(p).convert('RGBA')
                bg = Image.new('RGBA', im.size, (60, 62, 68, 255))
                bg.alpha_composite(im)
                sheet.paste(bg.convert('RGB').resize((T, T), Image.Resampling.NEAREST if ck == 'game'
                                                      else Image.Resampling.LANCZOS), (j * T + label_w, y + head))
    sheet.save(out)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    if sys.argv[1] == 'prep':
        prep(*sys.argv[2:5])
    else:
        compose(*sys.argv[2:4])
