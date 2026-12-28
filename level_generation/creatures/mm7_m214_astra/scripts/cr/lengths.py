"""Heights of elbow, wrist, fingertips, knee and ankle, native bitmap against model, one scale, floor on one line. lengths.py board out.png view... : pictures with a row scale to read the native landmarks."""
import sys
from view import *
from PIL import Image, ImageDraw
N = P.parent / 'mm7_m214/native'; mm = 1.7476 / 206; Q = 7; M = Model(); c = np.load(P / 'work/cr/clips.npz')
def joints(k='Standing', f=0):
    p = c[k + '|p'][f]; v, n = M.pose(c[k + '|R'][f], p, 1.); o = {}
    for s in 'LR':
        o |= {f'elbow {s}': p[RIG.ix[f'B_{s}_Forearm']], f'wrist {s}': p[RIG.ix[f'B_{s}_Hand']], f'knee {s}': p[RIG.ix[f'B_{s}_Calf']], f'ankle {s}': p[RIG.ix[f'B_{s}_Foot']], f'shoulder {s}': p[RIG.ix[f'B_{s}_UpperArm']]}; h = v[M.p == f'Hand.{s}']; o[f'fingertips {s}'] = h[h[:, 2].argmin()]
    return o, v, n
def board(out, views, k='Standing', f=0, r0=40, r1=256):
    J, v, n = joints(k, f); rows = [[], []]
    for nm, az in views:
        i = Image.open(N / f'm214{nm}.png').convert('RGBA'); a = np.array(i)[..., 3] > 0; b = Image.new('RGBA', i.size, (88, 95, 104, 255)); b.alpha_composite(i); x = np.nonzero(a[225:250])[1]; cx = int((x.min() + x.max()) / 2); w = 110; A = b.convert('RGB').crop((cx - w // 2, r0, cx + w // 2, r1)).resize((w * Q, (r1 - r0) * Q), 0); d = ImageDraw.Draw(A)
        for y in range(r0 + (-r0) % 10, r1, 10): d.line([(0, (y - r0) * Q), (w * Q, (y - r0) * Q)], fill=(200, 200, 90) if y % 50 == 0 else (110, 120, 130)); d.text((2, (y - r0) * Q), str(y), fill=(255, 255, 0))
        for x_ in range(0, w, 10): d.text((x_ * Q, 2), str(cx - w // 2 + x_), fill=(160, 255, 160))
        H = (r1 - r0) * mm; mid = (255.5 + .5 - (r0 + r1) / 2) * mm; im = M.draw(v, n, az, 0, np.array([0, -.02, mid]), H, (r1 - r0) * Q, 1, ('Arrow.live',), 0); B = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); o = (B.width - w * Q) // 2; B = B.crop((o, 0, o + w * Q, B.height)); d = ImageDraw.Draw(B); e = np.radians(az); rt = np.array([np.cos(e), np.sin(e), 0])
        for q, p in J.items(): X = w * Q / 2 + (p - [0, -.02, 0]) @ rt / mm * Q; Y = (256 - p[2] / mm - r0) * Q; d.line([(X - 40, Y), (X + 40, Y)], fill=(255, 60, 60), width=2); d.text((X + 42, Y - 6), f'{q} {255.5 - p[2] / mm:.0f}', fill=(255, 220, 220))
        rows[0].append(A); rows[1].append(B)
    W = [j for p in zip(*rows) for j in p]; o = Image.new('RGB', (sum(i.width for i in W), W[0].height)); x = 0
    for i in W: o.paste(i, (x, 0)); x += i.width
    o.save(out)
# native rows read off by hand from sa0..sa4 (enlarged ten times, brightened): mean over the views in which the point is seen
NAT = {'elbow R': (121, 'bend of the bare arm: sa1 121, sa2 121, sa0 121'), 'elbow L': (122, 'sa0 122..125, sa1 120..123'), 'wrist R': (145, 'narrowest: sa0 145, sa1 144, sa2 146'), 'wrist L': (145, 'under the guard: sa1 145, sa0 145'), 'fingertips R': (162.5, 'sa0 163, sa1 162, sa2 162, sa4 163'), 'fist L': (159, 'lowest edge: sa0 159, sa1 159, sa2 159'), 'knee R': (196, 'crease behind: sa2 196, sa1 197'), 'knee L': (193, 'bulge in front sa2 192, sa1 191, crease 195'), 'ankle R': (245, 'sa1, sa2'), 'ankle L': (245, 'sa1, sa2')}
def table():
    J, v, n = joints(); J['fist L'] = J['fingertips L']; print('Heights in Standing, rows of the native bitmap (1 row = 8.48 mm = .485 % of her height), floor 255.5; tolerance 1.5 % = 3.1 rows'); print(f'{"point":14s}{"native":>8s}{"model":>8s}{"rows":>7s}{"% of height":>13s}')
    for k, (r, t) in NAT.items(): m = 255.5 - J[k][2] / mm; print(f'{k:14s}{r:8.1f}{m:8.1f}{m - r:+7.1f}{100 * (r - m) / 206:+13.1f}   {t}')
    U = lambda a, b: np.linalg.norm(M.pos[RIG.ix[a]] - M.pos[RIG.ix[b]]) * 1000; h = J['fingertips R'] - J['wrist R']; print(f'bones, mm: upper arm {U("B_R_UpperArm", "B_R_Forearm"):.0f}, forearm {U("B_R_Forearm", "B_R_Hand"):.0f}, hand to the fingertips {1000 * np.linalg.norm(h):.0f}; thigh {U("B_R_Thigh", "B_R_Calf"):.0f}, shin {U("B_R_Calf", "B_R_Foot"):.0f}'); print('free arm shoulder to fingertips on the sprite (sa0 with sa2): upper arm 293, forearm 221, hand 171, together 685 mm'); print(f'crown row {255.5 - v[M.p == "Head"][:, 2].max() / mm:.1f}, native 49')
if __name__ == '__main__' and len(sys.argv) == 1: table()
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'board':
    AZ = dict(zip('01234', (0, -45, -90, -135, 180))); q = [a for a in sys.argv[3:] if not a.startswith('clip=')]; k = [a[5:].split(':') for a in sys.argv[3:] if a.startswith('clip=')]; k, f = (k[0][0], int(k[0][1])) if k else ('Standing', 0); board(sys.argv[2], [(a, AZ[a[-1]]) for a in q], k, f)
