"""Extra pictures for STOP A2: stop_a2_boards.py <out folder>: beside the installed native man in grey, the corpse from four sides, heights beside the original."""
import sys
from stage import *
from PIL import ImageDraw
O = Path(sys.argv[1]); O.mkdir(exist_ok=True); D = P / 'export'; GREY = (.728, .689, .644); s = Stage(D / 'mm6_natf.glb', {'LeafShield': D / 'mm6_natf_shield_astra.glb', 'ForearmBlade': D / 'mm6_natf_blade_astra.glb'}).load('Standing')
M = P.parents[2] / 'assets_dev/worlds/mm6/models/mm6_natm.glb'; m = Stage(M, {}).load('Standing'); v = m.pose(0); HM = v[:, 2].max(); HF = s.pose(0)[:, 2].max(); x, lab = [], []
for q, who, H in ((m, 'mm6_natm, installed', HM), (s, 'mm6_natf', HF)):
    V, F, c = q.scene(0, keep=[]); n = q.shade(0, [])
    for a, z, sz in ((0, .5, 1.06), (-60, .80, .40), (180, .80, .40), (0, .52, .36)): x.append(photo(view(V, F, GREY, n=n, az=a, el=3, at=(0, 0, H * z), size=H * sz, res=620, wh=1, ss=2, cull=True))); lab.append(f'{who} {a}')
board(x, 4, O / '07_beside_mm6_natm.png', lab)
s.load('Dead'); i = 3; at = tuple((s.point('B_Pelvis', i) + s.point('B_Neck', i)) / 2); x = [photo(view(*s.scene(i), n=s.shade(i), az=a, el=e, at=at, size=1.9, res=640, wh=1.25, ss=2, cull=True)) for a, e in ((0, 12), (90, 12), (180, 12), (-90, 12))]
x += [photo(view(*s.scene(i, keep=[]), n=s.shade(i, []), az=a, el=e, at=tuple(s.point('B_Pelvis', i)), size=.85, res=640, wh=1.25, ss=2, cull=True)) for a, e in ((0, 12), (90, 12), (180, 12), (-90, 12))]
board(x, 4, O / '08_corpse.png', [f'Dead, {a}' for a in (0, 90, 180, -90)] + [f'Dead, hip, {a}' for a in (0, 90, 180, -90)])
s.load('Standing'); NV = P.parent / 'mm6_natf/native_variants'; h = 1265; W = []
for k, az in ((0, 0), (2, -90), (4, 180)):
    im = Image.open(NV / f'natfsta{k}_796.png').convert('RGBA'); a = np.array(im)[..., 3] > 0; r = np.flatnonzero(a.any(1)); c = np.flatnonzero(a.any(0)); im = im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1)); im = im.resize((im.width * 5, h), Image.NEAREST); b = Image.new('RGB', (im.width + 20, h), (120, 125, 135)); b.paste(im, (10, 0), im); W.append(b)
    V, F, c = s.scene(0); W.append(photo(view(V, F, c, az=az, el=0, at=(0, 0, HF / 2), size=HF, res=h, wh=.62, ss=1, cull=True, n=s.shade(0))).convert('RGB'))
o = Image.new('RGB', (sum(w.width for w in W), h)); z = 0; d = ImageDraw.Draw(o)
for w in W: o.paste(w, (z, 0)); z += w.width
for p in range(5, 100, 5): d.line([(0, h * (1 - p / 100)), (z, h * (1 - p / 100))], fill=(220, 70, 70) if p % 10 == 0 else (110, 90, 100)); d.text((4, h * (1 - p / 100) - 12), str(p), fill=(255, 255, 255))
o.save(O / '09_heights_beside_original.png')
