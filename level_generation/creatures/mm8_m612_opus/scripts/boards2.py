"""Shape boards of STOP A: body high/game mesh, head (new, sprite, installed, masters), hands and feet, open-mouth test -> review/stopB/clay"""
from stand import *
from strip import *
from geo import Mesh
from oldglb import Glb
S = P / 'review/stopB/clay'; R, root, t, d, g = standing(); p = r.fk(R, root); G = Glb('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models/mm8_m612.glb'); X, F, J = G.verts('Standing', 0.); k = 1.7041 / np.ptp(X[:, 2]); z0 = X[:, 2].min(); c0 = X[:, :2].mean(0); fix = lambda x: (x - [*c0, z0]) * k; X = fix(X); grey = np.full((len(F), 3), .62)
def lab(a, s): im = Image.fromarray((np.clip(a[:, :, :3], 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((6, 4), s, fill=(255, 255, 0)); return np.asarray(im) / 255.
def fit(path, res, box=None): im = Image.open(path).convert('RGB'); im = im.crop(box) if box else im; im.thumbnail((res, res)); o = Image.new('RGB', (res, res), (45, 48, 54)); o.paste(im, ((res - im.width) // 2, (res - im.height) // 2)); return np.asarray(o) / 255.
old = lambda az, el, at, size, res: rast.view(X, F, grey, az, el, at, size, res, wh=1., ss=2)
# 1: detailed mesh and game mesh in the rest pose
C = []
for n in ('high', 'low'):
    m = Mesh.load(P / f'work/{n}.npz'); v, f, c = m.tris(); C += [lab(rast.view(v, f, c, az, 0, (0, .05, .88), 1.95, 640, wh=.95, ss=2), f'{"detailed" if n == "high" else "game"} mesh, {len(f)} triangles') for az in (0, 45, 90, 135, 180)]
rast.sheet(C, 5, S / '1_body_detailed_and_game_mesh_rest.png')
# 2: head
h = p[0, ix['B_Head']] + R[0, ix['B_Head']] @ BR[ix['B_Head']].T @ A(0, -.03, .075); q = fix(J['B_Head'][None])[0] + [0, -.03, .075]; V = [('front', 0, 0), ('three-quarter', 40, 5), ('his left', 90, 0), ('his right', -90, 0), ('back', 180, 0), ('above', 0, 70)]; C = []
for n, az, el in V: C.append(lab(cells(r, R, root, [0], az, el, at=tuple(h), size=.62, res=640, wh=1., floor=False)[0], 'new, ' + n))
for n, az, el in V: C.append(lab(old(az, el, tuple(q), .62, 640), 'installed, ' + n))
for v, fl in ((0, 0), (1, 1), (2, 1), (2, 0), (4, 0)):
    im = Image.open(P / f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); im = im.transpose(0) if fl else im; al = np.asarray(im)[:, :, 3] > 0; top = np.flatnonzero(al.any(1)).min(); xs = np.flatnonzero(al[top + 14:top + 45].any(0)); cx = int(xs.mean()); b = Image.new('RGBA', im.size, (45, 48, 54, 255)); b.alpha_composite(im); C.append(lab(np.asarray(b.convert('RGB').crop((cx - 40, top - 8, cx + 40, top + 72)).resize((640, 640), 0)) / 255., 'sprite'))
C.append(np.zeros_like(C[0])); M = P.parent / 'mm8_m612_claude/references_hd'
for n in ('01_front', '00_three_quarter', '03_left', '04_right', '02_back'): im = Image.open(M / f'{n}.png'); w, H = im.size; C.append(lab(fit(M / f'{n}.png', 640, (int(w * .22), int(H * .02), int(w * .78), int(H * .02 + w * .56))), 'master (invents scales and horns), ' + n))
C.append(np.zeros_like(C[0])); rast.sheet(C, 6, S / '2_head.png')
# 3: hands and feet
C = []
for q_ in 'RL':
    a = p[0, ix[f'B_{q_}_Hand']]; b = p[0, ix[f'B_{q_}_Finger31']]; a = tuple(a + (b - a) * 1.05); C += [lab(cells(r, R, root, [0], az, el, at=a, size=.36, res=560, wh=1., floor=False)[0], f'{"right" if q_ == "R" else "left"} hand') for az, el in ((0, 0), (90, 0), (-90, 0), (180, 0))]
a = fix(J['B_R_Hand'][None])[0] + [0, -.04, -.07]; C += [lab(old(az, el, tuple(a), .36, 560), 'installed hand') for az, el in ((0, 0), (90, 0), (-90, 0), (180, 0))]
for q_ in 'LR': a = p[0, ix[f'B_{q_}_Foot']]; C += [lab(cells(r, R, root, [0], az, el, at=(a[0], a[1] - .07, .13), size=.50, res=560, wh=1.)[0], f'{"right" if q_ == "R" else "left"} foot') for az, el in ((0, 8), (90, 4), (-90, 4), (160, 20))]
a = fix(J['B_L_Foot'][None])[0]; C += [lab(old(az, el, (a[0], a[1] - .07, .13), .50, 560), 'installed foot') for az, el in ((0, 8), (90, 4), (-90, 4), (160, 20))]
rast.sheet(C, 4, S / '3_hands_and_feet.png')
# mouth: whatever is seen from behind is magenta
x = r.skin(R[:1], p[:1])[0]; C = []; a = tuple(h + [0, -.05, -.09])
for az, el in ((0, 0), (0, -25), (0, 25), (45, 0), (-45, -15), (80, 0)):
    m = rast_dir(az, el) if 'rast_dir' in globals() else np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))]); n = np.cross(x[r.F[:, 1]] - x[r.F[:, 0]], x[r.F[:, 2]] - x[r.F[:, 0]]); c = np.where(((n @ m) < 0)[:, None], (1., 0, 1.), (.62, .62, .62)); C.append(lab(rast.view(x, r.F, c, az, el, a, .15, 480, wh=1., ss=2), f'{az} {el}'))
rast.sheet(C, 6, S / '2_mouth_backfaces_magenta.png')
