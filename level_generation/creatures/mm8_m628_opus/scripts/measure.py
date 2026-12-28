"""Sprite measurements: joints read off the five views (x from column 128, height above row 256, px), solved in 3D (his left, forward, up) with one free sideways shift per view;
limb thickness across the axis from the raw bitmap. -> work/targets.json, review/stop0/limb_table.txt, review/stop0/joints_on_sprite.png. 1 px = 1.2 / 140.87 m = 8.518 mm (rows A, B)."""
import json, math
from native_sheets import *
PX = 1.2 / 140.87076500163997; c = math.sqrt(.5); U = {0: (1, 0), 1: (c, c), 2: (0, 1), 3: (-c, c), 4: (-1, 0)}          # sideways axis of each view in (left, forward)
READ = {
 'sa': {'L_Ankle': {0: (27, 13), 1: (20, 13), 2: (5, 14), 3: (-12, 13), 4: (-16, 13)}, 'L_Knee': {0: (25, 57), 1: (37, 57), 2: (29, 57), 3: (3, 57), 4: (-18, 57)}, 'L_Toe': {0: (34, 3), 1: (38, 3), 2: (26, 4)},
        'R_Ankle': {0: (-13, 14), 1: (-31, 14), 2: (-29, 14), 3: (-7, 13), 4: (25, 14)}, 'R_Knee': {0: (-11, 56), 1: (-5, 55), 2: (8, 56), 3: (17, 55), 4: (24, 56)}, 'R_Toe': {0: (-14, 4), 1: (-20, 4), 2: (-11, 4)},
        'L_Hip': {0: (13, 99), 2: (10, 99)}, 'R_Hip': {0: (-6, 99), 2: (4, 99)}, 'L_Shoulder': {0: (24, 161), 4: (-14, 161)}, 'R_Shoulder': {0: (-17, 161), 1: (-16, 161), 2: (-3, 161), 3: (14, 161), 4: (28, 161)},
        'R_Elbow': {0: (-28, 133), 1: (-28, 132), 2: (-7, 132), 3: (20, 134), 4: (38, 132)}, 'R_Wrist': {0: (-26, 106), 1: (-16, 104), 2: (8, 104), 3: (29, 106), 4: (37, 106)}, 'L_Elbow': {0: (28, 130), 1: (14, 130), 4: (-16, 128)}, 'L_Wrist': {0: (44, 122), 1: (40, 121), 2: (13, 123), 4: (-36, 121)},
        'Chin': {0: (4, 172), 1: (8, 172), 2: (11, 172)}, 'HoodTop': {0: (3, 199), 1: (0, 199), 2: (0, 199), 3: (2, 199), 4: (8, 199)}, 'BowTop': {0: (54, 203), 1: (59, 203), 2: (34, 203), 3: (-10, 203), 4: (-44, 202)}, 'BowBottom': {0: (9, 54), 1: (-17, 55), 2: (-24, 54), 3: (-19, 55), 4: (0, 54)}, 'Grip': {0: (47, 119), 1: (45, 118), 2: (20, 118), 4: (-37, 118)}},
 'af': {'L_Ankle': {0: (27, 13), 1: (22, 13), 2: (5, 13), 3: (-10, 13), 4: (-16, 13)}, 'L_Knee': {0: (13, 61), 1: (4, 62), 2: (-4, 59), 4: (-5, 60)}, 'L_Toe': {0: (36, 3), 1: (38, 3), 2: (27, 4), 4: (-25, 3)},
        'R_Ankle': {0: (-44, 14), 1: (-105, 14), 2: (-104, 14), 3: (-37, 14), 4: (55, 14)}, 'R_Knee': {0: (-45, 57), 1: (-80, 57), 2: (-68, 57), 3: (-10, 57), 4: (57, 57)}, 'R_Toe': {0: (-63, 6), 1: (-117, 6), 2: (-97, 4), 4: (74, 4)},
        'L_Hip': {0: (9, 93), 2: (-50, 93)}, 'R_Hip': {0: (-9, 93), 2: (-58, 93)}, 'L_Elbow': {1: (-6, 153), 2: (-10, 152), 3: (-6, 152)}, 'L_Wrist': {1: (8, 152), 2: (20, 153), 3: (23, 153)}, 'R_Shoulder': {2: (-77, 151), 3: (-60, 151), 4: (1, 152)}, 'R_Elbow': {0: (-12, 161), 1: (-74, 161), 2: (-92, 162), 3: (-52, 161), 4: (24, 162)},
        'R_Wrist': {1: (-45, 161), 2: (-56, 162), 3: (-29, 162)}, 'HoodTop': {0: (1, 187), 1: (-45, 187), 2: (-60, 187), 3: (-35, 187), 4: (14, 187)}, 'BowTop': {0: (-4, 234), 1: (-3, 234), 2: (4, 234), 3: (12, 234), 4: (15, 234)}, 'BowBottom': {0: (-4, 69), 1: (-9, 69), 2: (2.5, 69), 3: (14, 69), 4: (16, 69)}, 'Grip': {0: (-5, 153), 1: (13, 152), 2: (25, 152), 3: (27, 153)}, 'Nock': {1: (-37, 162), 2: (-46, 162), 3: (-22, 162)}, 'Tip': {1: (25, 160), 2: (46, 160), 3: (42, 160)}}}
def solve(d):
    names = list(d); n = len(names); A, b = [], []
    for i, k in enumerate(names):
        for v, (x, h) in d[k].items(): r = np.zeros(2 * n + 5); r[2 * i:2 * i + 2] = U[v]; r[2 * n + v] = 1; A.append(r); b.append(x)
    for v in range(5): r = np.zeros(2 * n + 5); r[2 * n + v] = 3; A.append(r); b.append(0)                  # shifts stay small
    s, *_ = np.linalg.lstsq(np.array(A), np.array(b, float), rcond=None); e = np.abs(np.array(A) @ s - b)[:-5]
    return {k: [float(s[2 * i]), float(s[2 * i + 1]), float(np.mean([h for _, h in d[k].values()]))] for i, k in enumerate(names)}, s[2 * n:], e
J, SH = {}, {}
for f, d in READ.items(): J[f], SH[f], e = solve(d); print(f, 'mean error', e.mean().round(1), 'px, worst', e.max().round(1), 'shift per view', SH[f].round(1))
SEG = [('upper arm', 'Shoulder', 'Elbow'), ('forearm', 'Elbow', 'Wrist'), ('thigh', 'Hip', 'Knee'), ('shin', 'Knee', 'Ankle')]; out = ['Lengths in 3D, px (mm)']
for n, a, b in SEG:
    v = [(f, s, np.linalg.norm(np.subtract(J[f][s + a], J[f][s + b]))) for f in J for s in ('L_', 'R_') if s + a in J[f] and s + b in J[f]]; m = np.mean([x[2] for x in v]); out.append(f'{n:10s} ' + '  '.join(f'{f} {s[0]} {x:.1f}' for f, s, x in v) + f'   mean {m:.1f} px = {m * PX * 1000:.0f} mm')
for f, a, b in (('sa', 'L_Shoulder', 'R_Shoulder'), ('sa', 'L_Hip', 'R_Hip'), ('sa', 'BowTop', 'BowBottom'), ('af', 'BowTop', 'BowBottom'), ('af', 'Grip', 'Nock'), ('af', 'Nock', 'Tip')): x = np.linalg.norm(np.subtract(J[f][a], J[f][b])); out.append(f'{f} {a} to {b}: {x:.1f} px = {x * PX * 1000:.0f} mm')
out.append(''); out.append('Heights above the floor, part of the hood top (199.5 px)')
for k in ('L_Ankle', 'L_Knee', 'R_Knee', 'L_Hip', 'R_Wrist', 'L_Wrist', 'R_Elbow', 'L_Elbow', 'R_Shoulder', 'Chin', 'BowTop'): h = J['sa'][k][2]; out.append(f'  {k:11s}{h:6.1f} px {h * PX * 1000:5.0f} mm {h / 199.5 * 100:5.1f} %')
# thickness: from a point on the part, across the axis, until the picture ends or a stop colour begins
bone = lambda q: (q[..., 0] > 70) & (q[..., 0].astype(int) - q[..., 2] < 75) & (q[..., 0].astype(int) + q[..., 1] > 150); green = lambda q: (q[..., 1].astype(int) > q[..., 0].astype(int) + 8)
PR = [  # name, picture, point (x, height), axis angle in degrees from upright (positive leans right at the top), test
 ('skull, cheekbones', 'sa0', (3.5, 184), 90, None, (-4, 11)), ('hood at the eyes', 'sa0', (4, 187), 0, 'a'), ('hood at the chin', 'sa0', (3, 172), 0, 'a'), ('hood depth at the eyes', 'sa2', (0, 187), 0, 'a'), ('collar and coat at 158', 'sa4', (6, 158), 0, 'a'), ('coat at the breast, 142', 'sa0', (3, 142), 0, 'a'), ('coat depth at 142', 'sa2', (-4, 131), 0, 'a'), ('belt', 'sa0', (3, 119), 0, 'a'), ('belt from behind', 'sa4', (8, 119), 0, 'a'), ('hem of the coat, 95', 'sa4', (6, 95), 0, 'a'),
 ('L upper arm bone, middle', 'sa0', (0, 0), 0, None, (22, 25.4)), ('L upper arm bone, back view', 'sa4', (-15, 140), 6, 'a'), ('R upper arm bone', 'sa4', (32, 150), -20, 'a'), ('L forearm bones, both', 'af2', (0, 0), 0, None, (149, 155)), ('L elbow', 'af2', (-11, 153), 90, 'a'), ('R glove, upper edge', 'sa4', (39, 136), -14, 'a'), ('R glove, forearm', 'sa4', (39, 118), 0, 'a'), ('R glove, wrist', 'sa4', (38, 107), 6, 'a'), ('R fist, width', 'sa0', (0, 0), 0, None, (-31, -20)),
 ('R thigh, upper band', 'sa1', (-4, 80), 0, 'a'), ('R thigh between bands', 'sa0', (-9, 72), 0, 'a'), ('L breeches, middle', 'sa1', (0, 0), 0, None, (0, 18.5)), ('L breeches, hem', 'sa1', (36, 62), -15, 'a'), ('R boot, cuff', 'sa0', (-12, 54), 0, 'a'), ('R boot, below the cuff', 'sa0', (-12, 46), 0, 'a'), ('R boot, calf', 'sa4', (24, 38), 0, 'a'), ('R boot, calf from the side', 'sa2', (-9, 33), 40, 'a'), ('R boot, ankle', 'sa0', (-13, 19), 0, 'a'), ('R shoe, length', 'sa2', (-25, 4), 90, None, (-40, -10)),
 ('L shin, below the knee', 'sa0', (0, 0), 0, None, (24, 30)), ('L shin bones, middle', 'sa0', (26, 35), 0, 'a'), ('L shin bones, side', 'sa2', (0, 0), 0, None, (0, 7)), ('L ankle', 'sa0', (27, 15), 0, 'a'), ('L foot, length', 'sa2', (10, 3), 90, None, (0, 27)),
 ('bow limb rod, front', 'af0', (-8, 215), 0, None, (-9, -6)), ('bow limbs, both rods', 'af0', (0, 0), 0, None, (-9, 0)), ('bow limb depth', 'af2', (21, 212), -26, 'a'), ('steel plate, width', 'af0', (-5, 185), 0, None, (-11, 0)), ('riser width', 'af0', (-6, 136), 0, None, (-9, -3)), ('riser depth', 'af2', (0, 0), 0, None, (0, 8.5)), ('wheel', 'af2', (4, 235), 0, None, (-1, 9.5)), ('fan of arrows, width', 'af0', (-9, 121), 0, None, (-20, 3)), ('dish, width', 'ad0', (-10, 0), 0, None, (-21, 2)), ('dish, depth', 'af2', (14, 71), 0, None, (9, 18))]
rows = []
for r in PR:
    n, p, (x0, h0), ang, test = r[:5]
    if test is None: w = r[5][1] - r[5][0]
    else:
        a = load('m628' + p); m = a[..., 3] > 0; t = math.radians(ang); nx, ny = math.cos(t), -math.sin(t) * -1; s = []
        for q in (1, -1):
            d = 0.
            while 1:
                X, Y = x0 + 128 + q * d * math.cos(t), 256 - h0 + q * d * math.sin(t)
                if not (0 <= int(X) < 256 and 0 <= int(Y) < 256 and m[int(Y), int(X)]): break
                d += .1
            s.append(d)
        w = sum(s)
    rows.append((n, p, w)); 
out += ['', 'Thickness across the axis'] + [f'  {n:30s}{p}  {w:5.1f} px {w * PX * 1000:5.0f} mm' for n, p, w in rows]
(O / 'limb_table.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out)); json.dump({'px': PX, 'joints': J, 'shift': {k: v.tolist() for k, v in SH.items()}, 'thick': rows}, open(P / 'work/targets.json', 'w'), indent=1)
BONES = [('L_Hip', 'L_Knee'), ('L_Knee', 'L_Ankle'), ('L_Ankle', 'L_Toe'), ('R_Hip', 'R_Knee'), ('R_Knee', 'R_Ankle'), ('R_Ankle', 'R_Toe'), ('L_Hip', 'R_Hip'), ('L_Shoulder', 'L_Elbow'), ('L_Elbow', 'L_Wrist'), ('R_Shoulder', 'R_Elbow'), ('R_Elbow', 'R_Wrist'), ('L_Shoulder', 'R_Shoulder'), ('BowTop', 'Grip'), ('Grip', 'BowBottom'), ('Nock', 'Tip')]; S = Image.new('RGB', (2600, 2130), (105, 105, 105))
for r, f in enumerate(J):
    X = 0
    for v in range(5):
        a = load(f'm628{f}{v}'); b = [int(q) for q in box(a)]; b = (b[0] - 2, 256 - 246, b[2] + 2, 256); z = 4.3; im = Image.fromarray(a).crop(b); g = Image.new('RGB', im.size, (105, 105, 105)); g.paste(im, (0, 0), im); g = g.resize((int(g.width * z), int(g.height * z)), 0); d = ImageDraw.Draw(g)
        q = lambda k: ((J[f][k][0] * U[v][0] + J[f][k][1] * U[v][1] + SH[f][v] + 128 - b[0]) * z, (246 - J[f][k][2]) * z)
        for i, k in BONES:
            if i in J[f] and k in J[f]: d.line([q(i), q(k)], (0, 255, 255), 3)
        for k in J[f]: x, y = q(k); d.ellipse([x - 5, y - 5, x + 5, y + 5], (255, 0, 0))
        S.paste(g, (X, r * 1065)); X += g.width + 6
S.save(O / 'joints_on_sprite.png')
