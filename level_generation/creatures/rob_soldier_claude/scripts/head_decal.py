"""Coif decal of one tier's head paint from its head masters (2026-12-11).

Why: the head primitive's coif is two sheets; the outer one faces inward and the engine culls it, so the coif seen in
game is the inner, outward-facing sheet. Meshy painted the outer sheet from the masters and only inpainted the visible
one: a plain coif with no quilting, mail or lames, and the front's eye opening ghosted onto the back (the base head
has the same fault: review/head/diag_base.png). This projects the masters onto the visible coif instead.

How: per texel of the head layout (work/uv_head1.npz, rastered at 2x and box-averaged to 1K) its bind-pose point and
normal; each master view (head_projection.py: fitted on the helmet top, brim height and brim width, back faces culled
in its depth buffer) paints where it sees the point, weight max(0, n.d)^POWER (narrow seams: the C reviewers'
stepped lame lines at the diagonals). Skin-coloured master pixels never paint the coif. The decal replaces the paint
by the coif weight of the carried head mask (R helmet, G coif) times the view coverage; helmet, face and eyes keep
the Meshy paint. VIEWS per tier: C paints its sides from the left view (right = left flipped), as its request did.

Usage (project folder): python3 scripts/head_decal.py <tier> [power]
Reads textures/rob_head_<t>_raw.png (compose_head.py; kept once as rob_head_<t>_raw_meshy.png), writes the decal'd
rob_head_<t>_raw.png, re-grades it as compose_head.py, and review/head/decal_<t>.png (coverage, decal, result)."""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head_projection as HP  # noqa: E402
import texlib  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
EYE_LOW_Y = 1.668   # m; the eye whites sit at about 1.687 (head_face_probe.py); a front-master row cut (660) landed
                    # above them and painted the eyes over
VIEWS = {'a': None, 'b': None, 'c': ['front', 'left', 'back', 'right=left']}
tier = sys.argv[1]
power = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
S, S2 = 1024, 2048

raw = T / f'rob_head_{tier}_raw.png'
keep = T / f'rob_head_{tier}_raw_meshy.png'
if not keep.exists():
    shutil.copyfile(raw, keep)
paint = np.asarray(Image.open(keep).convert('RGB'), np.float64) / 255

layout = np.load(HERE / 'work' / 'uv_head1.npz')
r2 = HERE / 'work' / 'head1_raster2048.npz'
if not r2.exists():
    tri_id, bary = texlib.raster(layout['uv'], S2)
    np.savez_compressed(r2, tri_id=tri_id, bary=bary)
r = np.load(r2)
tri_id, bary = r['tri_id'], r['bary']
cov2 = tri_id >= 0
pos, tri, nrm = HP.head()
assert (layout['tri'] == tri).all()
P = (pos[tri[tri_id[cov2]]] * bary[cov2][:, :, None]).sum(1)
N = (nrm[tri[tri_id[cov2]]] * bary[cov2][:, :, None]).sum(1)
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

ms = HP.masters(HERE / 'requests' / f'head_masters_{tier}', pos, tri, HP.FACE, VIEWS[tier])
acc, wsum = np.zeros((len(P), 3)), np.zeros(len(P))
for name, m in ms.items():
    c, w = m.sample(P, N, power)
    hsv = np.asarray(Image.fromarray((c[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0] / 255
    skin = (hsv[:, 0] * 360 < 40) & (hsv[:, 1] > 0.28) & (hsv[:, 2] > 0.25)
    w = w * ~skin
    acc += c * w[:, None]
    wsum += w
    print(f'{name}: scale x {m.sx:.0f} y {m.sy:.0f} px/m, IoU {m.iou:.3f}, paints {np.mean(w > 0):.2f} of texels, '
          f'skin rejected {np.mean(skin & (w == 0)):.3f}')
dec2 = np.zeros((S2, S2, 3))
cvg2 = np.zeros((S2, S2))
dec2[cov2] = acc / np.maximum(wsum, 1e-9)[:, None]
cvg2[cov2] = np.clip(wsum / 0.15, 0, 1)


def down(a):
    return a.reshape(S, 2, S, 2, *a.shape[2:]).mean((1, 3))


cov_w = down(cov2.astype(np.float64))
dec = down(dec2 * cvg2[..., None]) / np.maximum(down(cvg2), 1e-9)[..., None]
cvg = down(cvg2) / np.maximum(cov_w, 1e-9)

# coif weight: the head mask carried to this layout (head_tier_regions.py does the same carry)
r1 = np.load(HERE / 'work' / 'head1_raster1024.npz')
t1, b1 = r1['tri_id'], r1['bary']
cov1 = t1 >= 0
before = np.load(HERE / 'work' / 'head_before.npz')
old_uv = before['uv'][before['tri']]
mask_old = np.asarray(Image.open(T / 'rob_head_final_region_mask.png').convert('RGBA'), np.float64) / 255
carried = np.zeros((S, S, 4))
carried[cov1] = texlib.bilinear(mask_old, (old_uv[t1[cov1]] * b1[cov1][:, :, None]).sum(1))
coif = np.clip((carried[..., 1] - 0.2) / 0.6, 0, 1)
# the face below the eye opening: the masters draw the coif up to the lower eyelid, the base mask's face hole reaches
# lower (a jagged grey band under the eyes): those texels take the decal too, skin-coloured master pixels excepted
y1k = np.full((S, S), np.inf)
y1k[cov1] = (pos[tri[t1[cov1]]][:, :, 1] * b1[cov1]).sum(1)
front = ms['front']
y_cut = EYE_LOW_Y
face_low = cov1 & (carried[..., 0] < 0.5) & (carried[..., 1] < 0.5) & (y1k < y_cut)
coif = np.maximum(coif, face_low.astype(np.float64))
print(f'face below the eyes (y < {y_cut:.3f} m): {int(face_low.sum())} texels join the coif decal')
alpha = coif * cvg
np.savez_compressed(HERE / 'work' / f'head_decal_{tier}.npz', coif=coif, cvg=cvg, alpha=alpha)   # for probes
out = paint * (1 - alpha[..., None]) + dec * alpha[..., None]
out = texlib.pad(out * 255, cov1) / 255
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(raw)
print(f'tier {tier}: coif texels {int((coif > 0.5).sum())}, decal covers {float(alpha[coif > 0.5].mean()):.3f} of them')

sheet = np.concatenate([np.repeat(alpha[..., None], 3, 2), np.clip(dec, 0, 1), paint, out], 1)
Image.fromarray((sheet * 255).astype(np.uint8)).resize((2048, 512)).save(HERE / 'review' / 'head' / f'decal_{tier}.png')
subprocess.run([sys.executable, str(HERE.parent / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(T / 'tp_head_ao_1k.png'),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.04', '--saturation', '1.05',
                str(raw)], check=True)
