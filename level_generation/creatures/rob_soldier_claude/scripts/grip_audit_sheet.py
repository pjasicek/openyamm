#!/usr/bin/env python3
"""Close-up sheet of the right-hand grip: per clip its worst gate frame (and the impact frame of Attack/AttackThrust),
three orthographic views framed on the right hand, in the hand/shaft frame of that frame:
  front = facing the back of the hand (camera on the dorsal side; a shaft over the back of the hand shows here),
  side  = profile from the thumb side (shaft axis vertical, back of the hand to the left),
  below = down the shaft from the butt end (the ring of fingers and thumb round the shaft).
Flat colours: palm skin beige, index blue, middle green, ring yellow, pinky violet, thumb red, forearm grey, shaft
brown (the shaft clipped to 9 cm either side of the hand; in 'below' to the hand's own span), shaft triangles with a
vertex beyond the dorsal skin magenta. Painter's algorithm, Lambert from the camera.
Usage: grip_audit_sheet.py <gate json> <out png> <title> [clip:frame ...]   (extra frames optional)"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from grip_audit_lib import FINGERS, Rig, metrics

gate = json.load(open(sys.argv[1]))
out_png, title = sys.argv[2], sys.argv[3]
extra = [a.split(':') for a in sys.argv[4:]]
rig = Rig(gate['body'], gate['prop'])
DORSAL = np.array(gate['dorsal_local'])
PANEL = 300
HALF = 0.085
COL = {'palm': (214, 178, 146), 'Index': (80, 150, 235), 'Middle': (90, 200, 120), 'Ring': (235, 205, 70),
       'Pinky': (195, 120, 225), 'Thumb': (235, 80, 60), 'forearm': (150, 150, 150)}
SHAFT = (120, 85, 55)
BAD = (255, 0, 255)
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
    FONT_B = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except OSError:
    FONT = FONT_B = ImageFont.load_default()
part_of = np.full(len(rig.sub), 'forearm', dtype=object)
for p in ('palm',) + FINGERS + ('Thumb',):
    part_of[np.searchsorted(rig.sub, rig.parts[p])] = p


def render(o, view):
    F = o['_frame']
    L = o['_L']
    u, nd, hc = F['u'], F['nd'], F['hc']
    ndp = nd - (nd @ u) * u
    ndp /= np.linalg.norm(ndp)
    w = np.cross(u, ndp)
    thumb = L[np.searchsorted(rig.sub, rig.parts['Thumb'])].mean(0)
    if (thumb - hc) @ w < 0:
        w = -w
    if view == 'front':
        d, up = ndp, u
    elif view == 'side':
        d, up = w, u
    else:
        d, up = -u, ndp
    right = np.cross(up, d)
    skin_a = (L[np.searchsorted(rig.sub, rig.skin_ids)] - F['c0']) @ u
    Q = rig.prop_pos
    aQ = (Q - F['c0']) @ u
    lo, hi = (skin_a.min() - 0.005, skin_a.max() + 0.005) if view == 'below' else (skin_a.min() - 0.09, skin_a.max() + 0.09)
    keepQ = (aQ >= lo) & (aQ <= hi)
    bad = np.zeros(len(Q), bool)
    bad[F['bad_shaft']] = True
    tris = []
    T = rig.prop_tris[keepQ[rig.prop_tris].all(1)]
    for t in T:
        tris.append((Q[t], BAD if bad[t].any() else SHAFT))
    for t in rig.sub_tris:
        parts = part_of[t]
        p = max(set(parts), key=list(parts).count)
        tris.append((L[t], COL[p]))
    centre = hc
    img = Image.new('RGB', (PANEL, PANEL), (40, 44, 52))
    dr = ImageDraw.Draw(img)
    items = []
    for P, c in tris:
        rel = P - centre
        x = rel @ right
        y = rel @ up
        z = rel @ d
        n = np.cross(P[1] - P[0], P[2] - P[0])
        nn = np.linalg.norm(n)
        if nn < 1e-12:
            continue
        lam = abs(n @ d) / nn
        shade = 0.35 + 0.65 * lam
        items.append((z.mean(), x, y, tuple(int(v * shade) for v in c)))
    items.sort(key=lambda it: it[0])            # far (most negative along d, away from the camera) first
    s = PANEL / (2 * HALF)
    for _, x, y, c in items:
        pts = [(PANEL / 2 + xi * s, PANEL / 2 - yi * s) for xi, yi in zip(x, y)]
        dr.polygon(pts, fill=c)
    dr.text((4, PANEL - 18), view, font=FONT, fill=(255, 255, 255))
    return img


def plane_cut(P3, a_plane, u, c0):
    """Segments where triangles (n, 3, 3) cross the plane a = a_plane along u: list of (p, q) 3D points."""
    a = (P3 - c0) @ u - a_plane                       # (n, 3)
    k = (a.min(1) < 0) & (a.max(1) >= 0)
    P3, a = P3[k], a[k]
    segs = []
    for tri, s in zip(P3, a):
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if (s[i] < 0) != (s[j] < 0):
                f = s[i] / (s[i] - s[j])
                pts.append(tri[i] + f * (tri[j] - tri[i]))
        if len(pts) == 2:
            segs.append(pts)
    return segs


def render_slice(o):
    """Cross-sections perpendicular to the shaft at the index, middle, ring and pinky proximal segments' axial centres,
    overlaid (skin outline in each finger's colour, the cut shaft white, the fitted radius dashed grey). Palm side
    (toward the hand) up."""
    F = o['_frame']
    L = o['_L']
    u, c0, nd = F['u'], F['c0'], F['nd']
    ndp = nd - (nd @ u) * u
    ndp /= np.linalg.norm(ndp)
    w = np.cross(u, ndp)
    img = Image.new('RGB', (PANEL, PANEL), (40, 44, 52))
    dr = ImageDraw.Draw(img)
    s = PANEL / (2 * 0.05)
    cx = cy = PANEL / 2

    def xy(p):
        rel = p - c0
        return (cx + (rel @ w) * s, cy - (rel @ ndp) * s)
    R = F['R']
    for k in range(0, 360, 12):
        a0, a1 = np.radians(k), np.radians(k + 6)
        dr.line([(cx + R * s * np.cos(a0), cy + R * s * np.sin(a0)), (cx + R * s * np.cos(a1), cy + R * s * np.sin(a1))],
                fill=(130, 130, 130))
    bodyT = L[rig.sub_tris]
    partT = np.array([max(set(part_of[t]), key=list(part_of[t]).count) for t in rig.sub_tris])
    propT = rig.prop_pos[rig.prop_tris]
    for f in FINGERS:
        seg_ids = np.searchsorted(rig.sub, rig.parts[f + '1'])
        a_f = float(np.median((L[seg_ids] - c0) @ u))
        for p, q in plane_cut(propT, a_f, u, c0):
            dr.line([xy(p), xy(q)], fill=(255, 255, 255), width=1)
        for part in ('palm', 'Thumb', f) + tuple(x for x in FINGERS if x != f):
            sel = partT == part
            col = COL[part] if part in (f, 'palm', 'Thumb') else tuple(int(c * 0.35) for c in COL[part])
            for p, q in plane_cut(bodyT[sel], a_f, u, c0):
                dr.line([xy(p), xy(q)], fill=col, width=2 if part == f else 1)
    dr.text((4, PANEL - 18), 'slices (palm side up, 10 cm)', font=FONT, fill=(255, 255, 255))
    return img


def label(clip, fi, o, kind):
    ok = o['pass']
    flags = ' '.join(f'{k}:{"ok" if v else "FAIL"}' for k, v in ok.items())
    l1 = f'{clip} frame {fi} t={o["t"]:.3f}s ({kind})'
    l2 = ('wrap I/M/R/P/T ' + '/'.join(str(o[f + '_wrap']) for f in FINGERS + ('Thumb',))
          + '  tip gap mm ' + '/'.join(f'{o[f + "_gap_mm"]:.0f}' for f in FINGERS + ('Thumb',)))
    l3 = (f'axis side {o["axis_side_mm"]:.0f} mm, channel {o["channel_mm"]:.0f} mm, thumb opp {o["thumb_opposite_deg"]:.0f}'
          f' deg, dorsal {o["dorsal_count"]} v ({o["dorsal_max_mm"]:.0f} mm), pen {o["penetration_mm"]:.0f} mm')
    return [l1, l2, l3, flags]


rows = []
for clip, c in gate['clips'].items():
    picks = [(c['worst'], 'worst')]
    if c.get('impact') is not None and c['impact'] != c['worst']:
        picks.append((c['impact'], 'impact'))
    for fi, kind in picks:
        rows.append((clip, fi, kind))
for clip, fi in extra:
    rows.append((clip, int(fi), 'extra'))
tiles = []
for clip, fi, kind in rows:
    t = gate['clips'][clip]['frames'][fi]['t']
    o = metrics(rig, clip, t, DORSAL)
    from grip_audit_lib import judge
    o['pass'] = judge(o)
    TW = 4 * PANEL
    tile = Image.new('RGB', (TW, PANEL + 72), (25, 27, 32))
    dr = ImageDraw.Draw(tile)
    for i, ln in enumerate(label(clip, fi, o, kind)):
        col = (255, 120, 120) if (i == 3 and 'FAIL' in ln) else (230, 230, 230)
        dr.text((6, 3 + 17 * i), ln, font=FONT_B if i == 0 else FONT, fill=col)
    for k, v in enumerate(('front', 'side', 'below')):
        tile.paste(render(o, v), (k * PANEL, 72))
    tile.paste(render_slice(o), (3 * PANEL, 72))
    tiles.append(tile)
cols = 2
nrow = (len(tiles) + cols - 1) // cols
tw, th = tiles[0].size
sheet = Image.new('RGB', (cols * tw + (cols + 1) * 8, nrow * th + (nrow + 1) * 8 + 40), (12, 12, 14))
ImageDraw.Draw(sheet).text((10, 10), title, font=FONT_B, fill=(255, 255, 255))
for i, tl in enumerate(tiles):
    sheet.paste(tl, (8 + (i % cols) * (tw + 8), 48 + (i // cols) * (th + 8)))
sheet.save(out_png)
print('SHEET', out_png, len(tiles), 'tiles')
