"""tx_zoom.py <out.jpg> <size> <az:el:joint:dx,dy,dz:span[:clip:frame[:tier]]> ...: textured close-ups of the painted model, any clip and frame."""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from tx_look import *
out, z = A[0], int(A[1]); Q = [a.split(':') + [None] * 3 for a in A[2:]]; g = G('', GL / 'mm7_m438.glb'); C_ = {}; col = min(4, len(Q)); im = Image.new('RGB', (col * z, -(-len(Q) // col) * z)); dr = ImageDraw.Draw(im)
for i, q in enumerate(Q):
    az, el, jn, d, sp, clip, fr, tier = q[:8]; clip, fr, tier = clip or 'Standing', int(fr or 0), tier or 'b'; k = (clip, fr, tier)
    if k not in C_: t, M, _ = mats(g, clip); j = int(np.abs(t - fr / 30).argmin()); C_[k] = (Model(clip, j, tier), M[j])
    m, M = C_[k]; o = (M[NAMES.index(jn)] @ np.r_[BIND['p'][NAMES.index(jn)] * 1000, 1])[:3] + [float(x) for x in d.split(',')]; im.paste(m.shot(float(az), float(el), o, float(sp), z), (i % col * z, i // col * z)); dr.text((i % col * z + 6, i // col * z + 4), ' '.join(A[2 + i].split(':')), fill=(255, 220, 120))
im.save(out, quality=92)
