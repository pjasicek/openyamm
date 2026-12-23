"""Share of texels that no painted view sees well (weight under .35), per material and per part (ASTRA_TIPS 16) -> work/maps/weak_<set>.png (red = weak)."""
from tex import *; from PIL import Image
for s in SIZE:
    z = np.load(P / f'work/paint/cls_{s}.npz'); c, w = z['cls'], z['w']; face, _, _ = raster(s); own = face >= 0; pn = np.where(own, names(s)[np.maximum(face, 0)], '').astype(str); bad = own & (w < .35)
    print(s, {x: round(float(bad[c == x].mean()), 2) for x in np.unique(c[own])}); r = sorted(((bad & (pn == x)).sum() / max((pn == x).sum(), 1), x, int((pn == x).sum())) for x in np.unique(pn[own])); print('   weakest parts', [(x, round(float(a), 2), n) for a, x, n in r[::-1][:14]])
    base = np.asarray(Image.open(P / f"work/maps/{dict(Body='m246', Head='m246_head', Sword='m246_sword')[s]}_basecolor.png").convert('RGB')).astype(float) * .5 + 60; base[bad] = (255, 30, 30); Image.fromarray(base.astype('u1')).save(P / f'work/maps/weak_{s}.png')
