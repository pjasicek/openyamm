"""stopc.py <out folder>: the painted pictures of STOP C2, model beside the enlarged native sprite at equal size: head, details, attack, corpse."""
import sys; O_ = sys.argv[1]; A_ = sys.argv[2:3]; sys.argv = [sys.argv[0], O_ + '/outline_overlay.png']; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
import thickness as th
from strip import *
import tx_look
TIER = (A_ or ['a'])[0]
def one(m, az, el, c, span, h, w=None, dist=None): w = w or h; S = max(h, w); i = m.shot(az, el, np.array(c, float), span * S / h, S); return i.crop(((S - w) // 2, (S - h) // 2, (S - w) // 2 + w, (S - h) // 2 + h))
O = Path(O_); N_ = P / 'review/lead_native'; G_ = G('', tx_look.GL / 'mm7_m438.glb'); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
CL = {c: mats(G_, c) for c in ('Standing', 'Attack', 'Dead')}
def pose(c, f): t, M, Sw = CL[c]; j = int(np.abs(t - f / 30).argmin()); return tx_look.Model(c, j, TIER), M[j]
def jt(M, n): return (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
def sheet(cells, cols, w, h, path):
    r = -(-len(cells) // cols); im = Image.new('RGB', (cols * w, r * h), (30, 34, 40)); d = ImageDraw.Draw(im)
    for i, (p, lab) in enumerate(cells): x, y = i % cols * w, i // cols * h; im.paste(p.resize((w - 4, h - 4), 1 if p.width >= w else 0), (x, y)); d.text((x + 6, y + 4), lab, fill=(255, 220, 120), font=fo)
    im.save(path, quality=90); print(path, im.size)
ms, M0 = pose('Standing', 0); hd = jt(M0, 'Head') + [0, -20, 95]
HS = Image.open(N_ / 'head.png').convert('RGB'); hs = lambda x, mir=False: (lambda q: q.transpose(0) if mir else q)(HS.crop((x - 165, 0, x + 165, 330)))
sheet([c for (a, e, t), (x, mir) in zip(((0, 0, 'front'), (-45, 0, 'his right, three quarter'), (-90, 0, 'his right'), (-135, 0, 'his right, from behind'), (180, 0, 'back'), (90, 0, 'his left')), ((332, 0), (1025, 0), (1846, 0), (2655, 0), (3330, 0), (1846, 1))) for c in ((hs(x, mir), 'sprite: ' + t + (' (mirrored)' if mir else '')), (one(ms, a, e, hd + [0, 0, -30], 375, 620, 620), 'model: ' + t))], 4, 624, 624, O / 'head_six.jpg')
# details at equal size: both pictures are scaled to 1000 lines of body height; model drawn again at three times that
S0, M1 = th.pics[0], None; view = {'front': (0, 0), 'side': (3, -90), 'back': (6, 180)}; D = []
def crop_s(v, x, y, w, h): a = Image.fromarray(th.pics[view[v][0]]); return a.crop((x, y, x + w, y + h)).resize((w * 3, h * 3), 0)
def crop_m(v, c, w, h): return one(ms, view[v][1], 0, c, h * 1.744, h * 3, w * 3)
R = lambda n: jt(M0, n)
for lab, v, sx, sy, c in (('torn shin', 'front', 0, 650, (R('R_Calf') + R('R_Foot')) / 2), ('torn shin', 'side', 0, 650, (R('R_Calf') + R('R_Foot')) / 2), ('torn shin', 'back', 240, 650, (R('R_Calf') + R('R_Foot')) / 2), ('ribs', 'side', 0, 230, R('Spine1') + [0, 0, 20]), ('ribs, stump', 'back', 270, 200, R('R_Forearm') + [60, 0, 60]), ('stump', 'front', 0, 230, R('R_Forearm') + [60, 0, 0]), ('club', 'side', 190, 370, R('L_Hand') + [0, -140, 0]), ('club', 'front', 260, 370, R('L_Hand') + [-10, 0, -30])):
    w, h = (190, 350) if 'shin' in lab else (190, 200); c = np.array(c, float); c[2] = 1744 * (1 - (sy + h / 2) / 1000); D.append((lab, crop_s(v, sx, sy, w, h), crop_m(v, c, w, h), v))
for nm, ids in (('shin_beside', [0, 1, 2]), ('ribs_stump_club_beside', [3, 4, 5, 6, 7])):
    c = [x for i in ids for x in ((D[i][1], f'sprite: {D[i][0]}, {D[i][3]}'), (D[i][2], f'model: {D[i][0]}, {D[i][3]}'))]; sheet(c, 6 if nm[0] == 's' else 4, 440, 810 if nm[0] == 's' else 463, O / (nm + '.jpg'))
A = Image.open(N_ / 'attack.png').convert('RGB'); W_ = A.width / 7; K_ = 1744 / 429; cells = []
for row, az in ((0, 0), (1, -90)):
    for i, n in enumerate('abcdefg'): q = Image.new('RGB', (400, 512), A.getpixel((3, 300))); q.paste(A.crop((round(i * W_), row * 512 + 12, round((i + 1) * W_), row * 512 + 512)), ((400 - round(W_)) // 2, 12)); cells.append((q, f'sprite a{n}{row * 2}'))
    for f in (5, 9, 13, 18, 20, 23, 28): q, _ = pose('Attack', f); cells.append((one(q, az, 0, (150, 0, 1020) if row == 0 else (0, -90, 1020), 512 * K_, 1024, 800), f'model f{f}'))
sheet(cells, 7, 390, 499, O / 'attack_beside.jpg')
m_, sp_ = pose('Dead', 0)[0], Image.open(N_ / 'misc.png').convert('RGB'); X = np.vstack([p[0] for p in m_.parts]); c = (X.min(0) + X.max(0)) / 2
sheet([(sp_.crop((1130, 230, 1500, 452)), 'sprite dd0')] + [(one(m_, a, e, c, s, 660, 1100), t) for a, e, s, t in ((-50, -14, 1250, 'model, as the sprite'), (-90, 0, 1300, 'side, floor level'), (90, -20, 1300, 'his left'), (-50, -40, 1400, 'three quarter'), (0, -89, 1700, 'from above'))], 3, 740, 446, O / 'corpse.jpg')
