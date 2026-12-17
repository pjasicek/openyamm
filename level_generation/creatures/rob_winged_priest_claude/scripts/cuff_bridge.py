"""Close both sleeves at the wrist on the source body, after swap_left_hand.

The two stubs interpenetrated jagged, open-ended sleeves. The right sleeve was
also split well above the wrist. Retain the intact rings at either end of each
gap and join those with a tapered sleeve, a turned edge and a narrow skin band.
The two half sleeves each get a chart in unused space on the existing atlas.
Resample the deleted cloth there, and restore the skin on the shared hand UVs.
Usage: cuff_bridge.py <body from export_body.py> <new body> <tier> [...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import binary_dilation
from scipy.spatial import cKDTree

from glb import Glb


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0')
RINGS = ((.785, .042), (.875, .035), (.920, .033), (.935, .035), (.963, .034), (.974, .024))
# Shared free 100x100 boxes in both body layouts, in base colour pixels.
BOXES = ((363, 0), (463, 0), (749, 0), (724, 507))
SIZE = 2048


def edges(t):
    return np.vstack([t[:, [i, (i + 1) % 3]] for i in range(3)])


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)


def mesh_mask(uv, faces, size):
    im = Image.new('L', (size, size))
    pen = ImageDraw.Draw(im)
    for tri in uv[faces] * size:
        pen.polygon(tri.ravel().tolist(), 1)
    return np.asarray(im) > 0


def skin_weight(t):
    return np.interp(t, [.5, .71, .785, .875, .92, .963, 1.], [0, .04, .15, .41, .61, .83, 1])


def restore_skin(img, hand, tier):
    """Remove the painted cuffs including the stars over the B knuckles.
    Both hands share these UVs. Interpolate within the nearest skin samples."""
    y, x = np.where(hand)
    col = img[y, x].astype(float)
    r, g, b = col.T
    valid = (r > 145) & (r > b + 17) & (r > g + 4)
    bad = np.zeros_like(hand)
    bad[y, x] = ~valid
    # Cover the original dark border and any small disconnected stars.
    mask = binary_dilation(bad, iterations=4)[y, x]
    query = np.stack([x, y], axis=1)
    dist, i = cKDTree(query[~mask]).query(query[mask], k=48)
    skin = col[~mask][i]
    mix = np.average(skin, axis=1)
    # Occlusion next to the newly built cuffs.
    shade = 1 - .08 * np.clip(dist[:, 0] / 18, 0, 1)
    img[y[mask], x[mask]] = np.rint(mix * shade[:, None]).astype(np.uint8)
    print(tier, 'hand texels restored', mask.sum(), '/', len(mask))
    return np.median(col[valid], axis=0)


def cloth_coords(arm, tri, uv):
    """Resample the old cloth in axial and angular coordinates, across seams."""
    src = tri[arm.sleeve]
    vals = np.stack([arm.t, np.cos(arm.th), np.sin(arm.th)], axis=-1)
    a, b = np.tril_indices(46)
    w = np.stack([45 - a, b, a - b], axis=1) / 45
    t, c, s = (w @ vals[src]).reshape(-1, 3).T
    tex = (w @ uv[src]).reshape(-1, 2)
    valid = (t > .4) & (t < .97)
    tree = cKDTree(np.stack([t[valid] * 5, c[valid], s[valid]], axis=1))
    y, x = np.indices((100, 100)) + .5
    tg = (y - 7) / 145 + .5
    width = np.interp(tg, [.5, .78, 1], [86, 78, 69])
    f = (x - 50) / width + .5
    for half in (0, 1):
        th = (f + half - 1) * np.pi
        # The old cuff overlaps the hand, so stop just short of the exposed
        # skin and distribute the remaining motif over the rolled hem.
        mapped = np.interp(tg, [.4, .75, .97], [.4, .75, .92])
        query = np.stack([mapped * 5, np.cos(th), np.sin(th)], axis=-1)
        _, k = tree.query(query)
        yield tex[valid][k]


def paint(arms, tri, uv, tiers):
    hand = mesh_mask(uv, tri[arms[1].hands], SIZE)
    other = mesh_mask(uv, tri[~(arms[0].hands | arms[1].hands)], SIZE)
    # Include bilinear samples along chart borders, even on thin fingers.
    hand = binary_dilation(hand, iterations=3) & ~other
    coords = [c for arm in arms for c in cloth_coords(arm, tri, uv)]
    out = ROOT / 'work/f3'
    for tier in tiers:
        for channel in ('basecolor', 'metal_rough', 'normal'):
            name = f'rob_{tier}_{channel}'
            colour = channel == 'basecolor'
            src = out / f'{name}_pre.png' if colour else ROOT / 'textures' / f'{name}.png'
            img = np.array(Image.open(src).convert('RGB'))
            ref = img.copy()
            if colour:
                skin = restore_skin(img, hand, tier)
            scale = SIZE // img.shape[0]
            for (x, y), st in zip(BOXES, coords):
                ix, iy = (st[::scale, ::scale] * len(img)).astype(int).transpose(2, 0, 1)
                patch = ref[iy, ix].astype(float)
                t = (np.arange(0, 100, scale) + .5 - 7) / 145 + .5
                if colour:
                    # The turned-in lip ends at .974. Its join to the wrist is skin.
                    patch[t >= .974] = skin
                    shade = np.interp(t, [.9, .92, .935, .963, .974, 1.08], [1, .84, 1.06, .92, .76, .97])
                    patch *= shade[:, None, None]
                elif channel == 'normal':
                    # Preserve the fine cloth grain, attenuate the old bevel.
                    patch = .35 * patch + .65 * np.array([128, 128, 255])
                x0, y0 = x // scale, y // scale
                img[y0:y0 + len(patch), x0:x0 + len(patch)] = np.clip(patch, 0, 255).astype(np.uint8)
            Image.fromarray(img).save(out / f'{name}.png')


def ease_short_edges(names, weld, pieces, arms, joints, weights):
    """Keep the nearby cloth from stretching with the wrong joint.

    The inside of the left sleeve follows the hip during the attack. Transfer
    those stray contributions onto the upper arm. Two short cloak edges beside
    the elbows also shear as the arms rise. Ease only their endpoint weights.
    """
    left = arms[0]
    torso = np.isin(joints, [names.index('Hips'), names.index('Spine02')])
    sel = ((pieces[weld] == left.body) & (left.t >= .2) & (left.t <= .5)
           & (left.radius < .09) & (torso & (weights > 0)).any(1))
    for k in np.flatnonzero(sel):
        weights[k, joints[k] == names.index('LeftArm')] += weights[k, torso[k]].sum()
        weights[k, torso[k]] = 0
        assert abs(weights[k].sum() - 1) < .001
    print('sleeve torso weights', sel.sum())
    for arm, sign in zip(arms, ('p', 'm')):
        anchor = names.index(f'Cloak_{sign}88_0')
        sel = ((joints[:, 0] == anchor) & (arm.t > .385) & (arm.t < .47)
               & (arm.radius < .071))
        ids = np.flatnonzero(sel)
        assert len(np.unique(weld[ids])) == 2, ids
        columns = np.unique(joints[ids])
        values = np.array([np.sum(weights[ids] * (joints[ids] == c), axis=1) for c in columns]).T
        values = .35 * values + .65 * values.mean(axis=0)
        order = np.argsort(-values, axis=1)[:, :4]
        top = np.take_along_axis(values, order, axis=1)
        joints[ids], weights[ids] = columns[order], top / top.sum(axis=1, keepdims=True)


class Sleeve:
    def __init__(self, names, bind, side, p, tri, weld, pieces):
        self.joints = [names.index(side + s) for s in ('ForeArm', 'Hand')]
        self.start, end = bind[self.joints]
        self.ax = unit(end - self.start)
        self.length = np.linalg.norm(end - self.start)
        self.u = unit(np.cross(self.ax, [0, 1, 0]))
        self.v = np.cross(self.ax, self.u)
        x, y, t = ((p - self.start) @ np.array([self.u, self.v, self.ax]).T).T
        self.t, self.th = t / self.length, np.arctan2(y, x)
        self.radius = np.hypot(x, y)
        t = self.t
        self.zone = (self.radius < .078) & (t > .3) & (t < 1.6)
        self.hand = pieces[weld[np.argmin(self.radius + (t - 1.3) ** 2)]]
        self.body = np.bincount(pieces[weld[self.zone & (t < .71)]]).argmax()
        self.sleeve = (pieces[weld[tri[:, 0]]] == self.body) & self.zone[tri].all(1)
        self.hands = pieces[weld[tri[:, 0]]] == self.hand
        self.cut = ((self.zone & (t > .71))[tri].any(1) & (pieces[weld[tri[:, 0]]] == self.body)
                    | (self.zone & (t < .98))[tri].any(1) & self.hands)
        self.side = side

    def ring(self, rim, weld, ids, pieces, piece):
        keep = (pieces[rim[:, 0]] == piece) & self.zone[ids[rim]].all(1)
        boundary = rim[keep]
        q = ids[np.unique(boundary)]
        q = q[np.argsort(self.th[q])]
        # Check that angular neighbours really are connected, in order.
        ordered = np.stack([weld[q], np.roll(weld[q], -1)], axis=1)
        assert len(boundary) == len(q) >= 8
        assert all(np.any((boundary == pair).all(1)) for pair in np.sort(ordered, axis=1))
        return q

    def profile(self, t):
        b = skin_weight(t)
        return self.joints + [0, 0], [1 - b, b, 0, 0]

    def bridge(self, rim, weld, ids, pieces, attrs, offset, box):
        p, n, uv, joints, weights = attrs
        upper = self.ring(rim, weld, ids, pieces, self.body)
        lower = self.ring(rim, weld, ids, pieces, self.hand)
        for k in np.flatnonzero(np.isin(weld, weld[np.r_[upper, lower]])):
            joints[k], weights[k] = self.profile(self.t[k])
        # Each row gives the angle, axial distance, position and normal, in angular order.
        def original(q):
            return self.th[q], self.t[q], p[q], n[q]

        rows = [original(upper)]
        theta = np.arange(16) * np.pi / 8 - np.pi
        direction = np.cos(theta[:, None]) * self.u + np.sin(theta[:, None]) * self.v
        for (t, r), slope in zip(RINGS, (.48, .3, -.12, -.18, .65, .95)):
            pos = self.start + t * self.length * self.ax + r * direction
            rows.append((theta, np.full_like(theta, t), pos, unit(direction + slope * self.ax)))
        rows.append(original(lower))
        verts, faces = [], []
        for half in range(2):
            last = None
            for row, (th, ts, pos, norm) in enumerate(rows):
                # Split every ring at the same two generatrices, up to the nearest
                # source vertex. Duplicate these endpoints for the two UV charts.
                i = np.argmin(np.abs(th))
                start, stop = ((0, i), (i, len(th)))[half]
                cols = np.arange(start, stop + 1)
                angle = np.r_[th, th[0] + 2 * np.pi][cols]
                angle = (angle - angle[0]) / (angle[-1] - angle[0])
                cur = []
                for k, f in zip(cols % len(th), angle):
                    t = ts[k]
                    width = np.interp(t, [.5, .78, 1], [86, 78, 69])
                    x = 50 + (f - .5) * width
                    y = 7 + (t - .50) * 145
                    tex = (np.array(BOXES[box + half]) + [x, y]) / SIZE
                    cur.append((offset + len(verts), f))
                    verts.append((pos[k], norm[k], tex, *self.profile(t)))
                if last is not None:
                    a = b = 0
                    while a < len(last) - 1 or b < len(cur) - 1:
                        lo, hi = last[a][0], cur[b][0]
                        if b == len(cur) - 1 or (a < len(last) - 1 and last[a + 1][1] <= cur[b + 1][1]):
                            a += 1
                            faces.append((lo, last[a][0], hi))
                        else:
                            b += 1
                            faces.append((lo, cur[b][0], hi))
                last = cur
        print(self.side, 'rings', len(upper), len(lower), 'cut', self.cut.sum(), 'new', len(faces))
        return list(zip(*verts)), np.asarray(faces)


def build(src, dst, tiers):
    g = Glb(src)
    doc = g.doc
    s = doc['skins'][0]
    names = [doc['nodes'][i]['name'] for i in s['joints']]
    bind = np.linalg.inv(g.accessor(s['inverseBindMatrices']).reshape((-1, 4, 4)).transpose(0, 2, 1))[:, :3, 3]
    prim = doc['meshes'][0]['primitives'][0]
    tri = g.accessor(prim['indices']).reshape((-1, 3))
    attrs = [g.accessor(prim['attributes'][k]) for k in FIELDS]
    p, n, uv, joints, weights = attrs
    _, ids, weld = np.unique(np.round(p / 5e-5).astype(np.int32), axis=0, return_index=True, return_inverse=True)
    weld = weld.ravel()
    e = edges(weld[tri])
    _, pieces = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(ids),) * 2), directed=False)
    arms = [Sleeve(names, bind, side, p, tri, weld, pieces) for side in ('Left', 'Right')]
    ease_short_edges(names, weld, pieces, arms, joints, weights)
    kept = tri[~(arms[0].cut | arms[1].cut)]
    occupied = mesh_mask(uv, kept, SIZE)
    for x, y in BOXES:
        assert not occupied[y:y + 100, x:x + 100].any()
    e, count = np.unique(np.sort(edges(weld[kept]), axis=1), axis=0, return_counts=True)
    new_tri, new_attrs = kept, attrs
    for i, arm in enumerate(arms):
        add, faces = arm.bridge(e[count == 1], weld, ids, pieces, attrs, len(new_attrs[0]), 2 * i)
        new_attrs = [np.concatenate((a, b)) for a, b in zip(new_attrs, add)]
        new_tri = np.vstack((new_tri, faces))
    # The second bridge also changed weights on retained vertices.
    new_attrs[3][:len(p)], new_attrs[4][:len(p)] = joints, weights
    used, remap = np.unique(new_tri, return_inverse=True)
    for key, data in zip(FIELDS, new_attrs):
        g.set_accessor(prim['attributes'][key], data[used])
    g.set_accessor(prim['indices'], remap.ravel())
    g.save(dst)
    if tiers:
        paint(arms, tri, uv, tiers)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3:])
