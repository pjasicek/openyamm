"""Pictures for STOP A of the Claude round, all from export/: stop_a_boards.py <out folder>. Back faces are left out as in the game (a gap would show in magenta)."""
import sys
from stage import *
from PIL import Image
O = Path(sys.argv[1]); O.mkdir(exist_ok=True); D = P / 'export'; PROPS = {'LeafShield': D / 'mm6_natf_shield_astra.glb', 'ForearmBlade': D / 'mm6_natf_blade_astra.glb'}
s = Stage(D / 'mm6_natf.glb', PROPS).load('Standing'); GREY = (.728, .689, .644); NV = P.parent / 'mm6_natf/native_variants'
def sprite(i, h, w):
    """the original picture i (796), her crown and sole at the same rows as on our picture"""
    im = Image.open(NV / f'natfsta{i}_796.png').convert('RGBA'); a = np.array(im)[..., 3] > 0; r = np.flatnonzero(a.any(1)); c = np.flatnonzero(a.any(0)); im = im.crop((c[0], r[0], c[-1] + 1, r[-1] + 1)); k = h / (im.height); im = im.resize((int(im.width * k), int(h)), Image.LANCZOS); return im
V, F, c = s.scene(0); SN = s.shade(0); H = s.pose(0)[:, 2].max(); size = 2.05; res = 900; cells = []
for i in range(5):
    im = photo(view(V, F, GREY, n=SN, az=-45 * i, el=0, at=(0, 0, .885), size=size, res=res, wh=.62, ss=2, cull=True)); W = im.width; px = res / size; top = res / 2 - (H - .885) * px; ref = Image.new('RGB', (W, res), (43, 47, 53)); n = 253 / 253
    sp = sprite(i, H * px, W); ref.paste(sp, ((W - sp.width) // 2, int(top)), sp); cells += [ref, im]
board([cells[k] for k in (0, 2, 4, 6, 8)] + [cells[k] for k in (1, 3, 5, 7, 9)], 5, O / '01_five_views.png', ['original front', 'original 45', 'original right', 'original 135', 'original back', 'model front', 'model 45', 'model right', 'model 135', 'model back'])
a = [(0, 0), (-35, 0), (-90, 0), (-145, 0), (180, 0), (145, 0), (90, 0), (35, 0)]
hc = tuple(s.point('B_Head', 0) + [0, -.02, .09]); board([photo(view(V, F, GREY, n=SN, az=x, el=e, at=hc, size=.40, res=560, wh=1, ss=2, persp=1.0, cull=True)) for x, e in a], 4, O / '02_head_1m.png', [f'{x} degrees, 1 m' for x, _ in a])
from geo import Mesh
m = Mesh.load(P / 'work/detail_low.npz'); VS, FS, _ = m.tris(); N = vnorm(VS, FS); hh = np.vstack([m.p['Eye.L'][0], m.p['Eye.R'][0]]).mean(0); hh[1] = -.03
board([photo(view(VS, FS, GREY, az=x, el=e, at=hh, size=.40, res=560, wh=1, ss=2, persp=1.0, n=N)) for x, e in a], 4, O / '03_head_sculpt_1m.png', [f'{x} degrees, sculpt for the normal map, 1 m' for x, _ in a])
hand = []; lab = []
for k, prop in (('R', 'ForearmBlade'), ('L', 'LeafShield')):
    for x in (0, -60, -120, 180, 120, 60):
        U, G, _ = s.scene(0, keep=[prop] if k == 'R' else []); at = tuple(s.point(f'B_{k}_Hand', 0) + [0, -.02, -.05 if k == 'R' else 0]); hand.append(photo(view(U, G, GREY, n=s.shade(0, [prop] if k == 'R' else []), az=x, el=8, at=at, size=.27, res=420, wh=1, ss=2, cull=True))); lab.append(f'{k} hand {x}')
board(hand, 6, O / '04_hands.png', lab)
parts = [('chest and torc', (0, 0, 1.36), .52, (0, -45, 180)), ('shoulder feathers', tuple(s.point('B_R_UpperArm', 0) + [0, 0, -.02]), .5, (-20, -90, -150)), ('forearm feathers', tuple(s.point('B_R_Hand', 0) * .6 + s.point('B_R_Forearm', 0) * .4), .42, (0, -90, 180)), ('hip', (0, 0, .92), .6, (0, -45, 60))]
x = []; lab = []
for n, at, z, az in parts:
    for q in az: x.append(photo(view(*s.scene(0, keep=['ForearmBlade'])[:2], GREY, n=s.shade(0, ['ForearmBlade']), az=q, el=4, at=at, size=z, res=560, wh=1, ss=2, cull=True))); lab.append(f'{n} {q}')
board(x, 3, O / '05_details.png', lab)
sv, sf, sc, _ = s.props['LeafShield']; q = s.prop('LeafShield', 0); mid = (q.max(0) + q.min(0)) / 2; n_ = s.B['LeafShield'][0]
R = C @ n_[:3, :3]; own = (q - mid) @ R; own = own @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T if False else np.c_[own[:, 0], own[:, 2], own[:, 1]] * [1, 1, 1]
ims = [photo(view(own, sf[:, ::-1], GREY, az=z, el=0, at=(0, 0, 0), size=1.62, res=700, wh=.6, ss=2)) for z in (0, 180, 90, 40)]; board(ims, 4, O / '06_shield.png', ['outside or grip side', 'other side', 'edge', 'quarter'])
print('boards done', H)
