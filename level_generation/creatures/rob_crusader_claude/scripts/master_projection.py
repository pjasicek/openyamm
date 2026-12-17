"""Orthographic mapping between the body's bind pose and a tier's front/back masters, shared by decal_masters.py.

Positions: the Standing pose at 0 s. Facing: the toes point forward (toe vertices, y < 0.06 m, against the ankle). Front master: image x grows with the
character's left (+x when the model faces +z), image y down. Scale and offset: the posed height (soles to helmet top) and x-centre
fitted to the master's alpha box (the masters are outline-fitted to renders of this body, iou ~0.93).
Usage (check): master_projection.py <masters dir> <out overlay png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]


def body():
    """layout triangle corners (6428, 3, 3) posed as Standing at 0 s (the export's LOD0 has the layout's triangle order
    and corner positions; the masters show the standing pose, not the T bind pose)"""
    sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
    from glb_pose import Glb, Model
    import json
    cfg = json.load(open(HERE / 'rob.json'))
    lay = np.load(HERE / cfg['layout'])
    m = Model(Glb(HERE / 'export' / f"rob_{cfg['family']}.glb"))
    pr = m.primitives[0]
    assert np.abs(pr['positions'][pr['triangles']] - lay['xyz']).max() < 1e-6
    posed = m.skinned_positions(m.world(m.sample('Standing', 0.0)))
    global TOP
    TOP = max(float(posed[k][0][:, 1].max()) for k in range(min(2, len(posed))))  # body (and head set) top
    return posed[0][0][pr['triangles']]


TOP = None


def facing(xyz):
    v = xyz.reshape(-1, 3)
    low = v[v[:, 1] < 0.06]
    ank = v[(v[:, 1] > 0.08) & (v[:, 1] < 0.14)]
    return 1.0 if np.median(low[:, 2]) > np.median(ank[:, 2]) else -1.0


def fit(alpha, xyz, view='front'):
    """returns (s, cx, cy): pixel = (cx + s * h, cy - s * y), h the horizontal coordinate of project()"""
    v = xyz.reshape(-1, 3)
    rows = np.flatnonzero((alpha > 128).any(1))
    cols = np.flatnonzero((alpha > 128).any(0))
    s = (rows.max() - rows.min()) / (TOP - v[:, 1].min())   # the masters' alpha runs from the soles to the helmet top
    cy = rows.max() + s * v[:, 1].min()
    cx = (cols.min() + cols.max()) / 2                    # the body's midline is x = 0, the masters symmetric
    if view in ('left', 'right'):                         # side views: the figure's depth centred on the alpha box
        cx -= s * (v[:, 2].min() + v[:, 2].max()) / 2 * (-1 if view == 'left' else 1) * FACE[0]
    return s, cx, cy


FACE = [1.0]


def project(P, view, fitp, face):
    """pixel coordinates of posed points P (..., 3) in the front (01), back (02), left (03) or right (04) master.
    Facing +z: front image x grows with +x, back with -x, left (camera on the character's left) with -z, right with +z"""
    s, cx, cy = fitp
    h = {'front': P[..., 0] * face, 'back': -P[..., 0] * face, 'left': -P[..., 2] * face,
         'right': P[..., 2] * face}[view]
    return cx + s * h, cy - s * P[..., 1]


if __name__ == '__main__':
    D, OUT = Path(sys.argv[1]), sys.argv[2]
    xyz = body()
    face = facing(xyz)
    tiles = []
    FACE[0] = face
    for view, name in (('front', '01_front.png'), ('back', '02_back.png'), ('left', '03_left.png'),
                       ('right', '04_right.png')):
        m = Image.open(D / name).convert('RGBA')
        a = np.asarray(m)[..., 3]
        fp = fit(a, xyz, view)
        bg = Image.new('RGBA', m.size, (128, 128, 128, 255)); bg.alpha_composite(m)
        d = ImageDraw.Draw(bg)
        px, py = project(xyz, view, fp, face)
        for k in range(0, len(xyz), 1):
            d.polygon([(px[k, c], py[k, c]) for c in range(3)], outline=(255, 255, 0, 255))
        print(view, 'facing', face, 'fit s %.1f cx %.1f cy %.1f' % fp)
        tiles.append(bg.convert('RGB'))
    w, h = tiles[0].size
    sheet = Image.new('RGB', (len(tiles) * w, h))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * w, 0))
    sheet.resize((sheet.width // 2, h // 2)).save(OUT)
