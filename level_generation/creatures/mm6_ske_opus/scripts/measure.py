"""Limb table of the native sprite (raw bitmaps). Landmarks were picked by eye on the pixel grids (native_sheet.py); a projection can only
shorten a bone, so the length is the longest of the views. Shaft widths: opaque run across the bone, median of the middle part, in pixels.
-> work/measure.json, review/stop0/limb_table.png and a printed table; with the installed model beside it. System python3 (PIL, numpy)."""
import json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_ske/native'; R = P.parents[2]; H = 1.546; PX = 273.
# part: list of (frame, a, b, measure width?)
L = {
 'upper arm':  [('skesta0', (127, 107), (106, 142), 1), ('skesta2', (151, 92), (138, 113), 1), ('skewad2', (162, 97), (131, 116), 1), ('skeate0', (155, 134), (174, 162), 1)],
 'forearm':    [('skesta0', (106, 142), (81, 173), 0), ('skewaa2', (176, 132), (214, 157), 0), ('skewad2', (131, 116), (101, 154), 0), ('skewaa2', (133, 127), (111, 160), 0)],
 'hand':       [('skewaa2', (111, 160), (106, 184), 0), ('skewad2', (209, 166), (228, 163), 0), ('skeatb0', (207, 116), (229, 121), 0)],
 'thigh':      [('skesta0', (143, 174), (115, 241), 1), ('skesta0', (168, 172), (189, 241), 1), ('skesta2', (147, 165), (157, 235), 1), ('skewaa2', (150, 180), (198, 224), 1), ('skewad2', (149, 182), (200, 230), 1), ('skewad2', (135, 183), (125, 249), 1)],
 'shin':       [('skesta0', (115, 241), (116, 309), 0), ('skesta2', (157, 235), (135, 309), 0), ('skewaa2', (200, 226), (219, 298), 0), ('skewad2', (125, 249), (63, 293), 0), ('skewad2', (203, 231), (207, 306), 0)],
 'foot':       [('skesta2', (128, 316), (170, 318), 0), ('skewad2', (204, 310), (240, 297), 0), ('skewaa2', (54, 296), (83, 318), 0)],
 'neck':       [('skesta2', (160, 61), (152, 85), 0), ('skewaa2', (168, 70), (162, 89), 0)]}
W = {   # single shafts and gaps: (frame, a, b): the run across the line at its middle
 'humerus shaft': [('skesta0', (127, 107), (106, 142)), ('skeate0', (193, 133), (210, 135))],   # elsewhere the arm lies over the ribs
 'ulna shaft':    [('skewaa2', (131, 130), (109, 160)), ('skewad2', (128, 118), (100, 152))],
 'radius shaft':  [('skewaa2', (134, 132), (117, 158)), ('skewad2', (131, 120), (106, 154))],
 'femur shaft':   [('skesta0', (143, 174), (115, 241)), ('skesta0', (181, 185), (189, 236)), ('skesta2', (149, 172), (157, 232)), ('skewaa2', (131, 180), (117, 246)), ('skewaa2', (156, 184), (196, 222)), ('skewad2', (152, 183), (199, 227))],
 'tibia shaft':   [('skesta0', (115, 250), (117, 304)), ('skesta0', (192, 250), (195, 304)), ('skewaa2', (203, 232), (217, 294)), ('skeatb0', (116, 256), (117, 304))],
 'fibula shaft':  [('skesta0', (197, 252), (199, 302)), ('skeatb0', (113, 262), (114, 304)), ('skeatb0', (195, 258), (196, 304))]}
X = {   # spans read off the grids: (low, high)
 'skull width': ('skesta0', 139, 161), 'skull depth': ('skesta2', 153, 181), 'skull and jaw height': ('skesta0', 47, 79), 'jaw width': ('skesta0', 141, 158),
 'shoulder joints apart': ('skesta0', 127, 178), 'ribcage width': ('skesta0', 134, 174), 'ribcage height': ('skesta0', 93, 137), 'ribcage depth': ('skesta2', 140, 173),
 'waist column width': ('skesta0', 151, 160), 'open waist height': ('skesta0', 137, 149), 'pelvis width': ('skesta0', 135, 178), 'pelvis height': ('skesta0', 149, 182), 'pelvis depth': ('skesta2', 139, 159),
 'hip joints apart': ('skesta0', 143, 168), 'knees apart': ('skesta0', 115, 189), 'ankles apart': ('skesta0', 116, 197), 'knee width': ('skesta0', 109, 123), 'kneecap': ('skesta0', 110, 115)}
Y = {'crown': 47, 'eyes': 60, 'chin': 79, 'collar bones': 92, 'shoulder (his left)': 97, 'rib arch': 137, 'pelvis top': 149, 'hip joint': 173, 'knee': 241, 'ankle': 309, 'sole': 320}
A = {}
def alpha(f):
    if f not in A: A[f] = np.asarray(Image.open(N / f'{f}.png').convert('RGBA'))[..., 3] > 0
    return A[f]
def run(f, a, b, lo=.35, hi=.65):
    m = alpha(f); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); out = []
    for t in np.linspace(lo, hi, 21):
        c = a + (b - a) * t + .5; s = np.arange(-9, 9.01, .1); q = (c + n * s[:, None]).astype(int); o = m[q[:, 1].clip(0, m.shape[0] - 1), q[:, 0].clip(0, m.shape[1] - 1)]; near = np.where(o & (np.abs(s) < 1.6))[0]
        if not len(near): continue
        i = near[np.abs(s[near]).argmin()]; j = k = i
        while j > 0 and o[j - 1]: j -= 1
        while k < len(s) - 1 and o[k + 1]: k += 1
        out.append((k - j + 1) * .1)
    return float(np.median(out)) if out else float('nan')
length = {k: [round(float(np.hypot(b[0] - a[0], b[1] - a[1])), 1) for _, a, b, _ in v] for k, v in L.items()}; length = {k: (max(v), v) for k, v in length.items()}
width = {k: [round(run(*q), 1) for q in v] for k, v in W.items()}
# the installed model, bind pose, y up
def load(p): b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
g, buf = load(R / 'assets_source/worlds/mm6/models/mm6_ske.glb')
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; c = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]); s = v.get('byteStride', t.itemsize * c)
    return np.ndarray((a['count'], c), t, buf, v.get('byteOffset', 0) + a.get('byteOffset', 0), (s, t.itemsize)).astype(float)
s = g['skins'][0]; J = {g['nodes'][n]['name'].split(':')[-1]: np.linalg.inv(m)[:3, 3] for n, m in zip(s['joints'], acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1))}
no = next(n for n in g['nodes'] if n.get('name') == 'Skeleton' and 'mesh' in n); V = np.vstack([acc(p['attributes']['POSITION']) for p in g['meshes'][no['mesh']]['primitives']]); up = V[:, 1].max() - V[:, 1].min()
d = lambda a, b: float(np.linalg.norm(J[a] - J[b])) / up * 100
old = {'upper arm': d('LeftArm', 'LeftForeArm'), 'forearm': d('LeftForeArm', 'LeftHand'), 'thigh': d('LeftUpLeg', 'LeftLeg'), 'shin': d('LeftLeg', 'LeftFoot'), 'shoulder joints apart': d('LeftArm', 'RightArm'), 'hip joints apart': d('LeftUpLeg', 'RightUpLeg')}
pc = 100 / PX; rows = [('length', 'native px', '% of height', 'metres at 1.546', 'installed %')]
for k, (m, v) in length.items(): rows.append((k, f'{m:.0f}   ({", ".join(f"{x:.0f}" for x in v)})', f'{m * pc:.1f}', f'{m / PX * H:.3f}', f'{old[k]:.1f}' if k in old else ''))
rows.append(('width of shafts', '', '', '', ''))
for k, v in width.items(): m = float(np.median(v)); rows.append((k, f'{m:.1f}   ({", ".join(f"{x:.1f}" for x in v)})', f'{m * pc:.2f}', f'{m / PX * H:.4f}', ''))
rows.append(('spans', '', '', '', ''))
for k, (f, a, b) in X.items(): rows.append((k, f'{b - a}   {f}', f'{(b - a) * pc:.1f}', f'{(b - a) / PX * H:.3f}', f'{old[k]:.1f}' if k in old else ''))
rows.append(('heights over the sole (front)', '', '', '', ''))
for k, y in Y.items(): rows.append((k, f'{320 - y}', f'{(320 - y) * pc:.1f}', f'{(320 - y) / PX * H:.3f}', ''))
for r in rows: print(f'{r[0]:31s}{r[1]:34s}{r[2]:>12s}{r[3]:>17s}{r[4]:>13s}')
json.dump(dict(length={k: v[0] / PX * H for k, v in length.items()}, width={k: float(np.median(v)) / PX * H for k, v in width.items()}, span={k: (b - a) / PX * H for k, (f, a, b) in X.items()}, height={k: (320 - y) / PX * H for k, y in Y.items()}), open(P / 'work/measure.json', 'w'), indent=1)
K = 5; cells = []
for f in ('skesta0', 'skesta2', 'skewaa2', 'skewad2'):
    i = Image.open(N / f'{f}.png').convert('RGBA'); b = i.getbbox(); c = Image.new('RGB', ((b[2] - b[0]) * K, (b[3] - b[1]) * K), (96, 100, 106)); q = i.crop(b).resize(c.size, Image.NEAREST); c.paste(q, (0, 0), q); e = ImageDraw.Draw(c); z = lambda p: ((p[0] - b[0] + .5) * K, (p[1] - b[1] + .5) * K)
    for k, v in L.items():
        for fr, p0, p1, _ in v:
            if fr == f:
                e.line([z(p0), z(p1)], (0, 230, 255), 2)
                for p in (p0, p1): u = z(p); e.ellipse([u[0] - 5, u[1] - 5, u[0] + 5, u[1] + 5], outline=(255, 60, 200), width=2)
    cells.append(c)
o = Image.new('RGB', (sum(c.width + 8 for c in cells), max(c.height for c in cells)), (30, 30, 30)); x = 0
for c in cells: o.paste(c, (x, o.height - c.height)); x += c.width + 8
o.save(P / 'review/stop0/limb_table.png'); print(P / 'review/stop0/limb_table.png', o.size)
