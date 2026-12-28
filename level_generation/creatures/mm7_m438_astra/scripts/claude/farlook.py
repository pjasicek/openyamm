"""farlook.py <out dir>: every far level beside the near model at the largest size the game shows it (550, 220, 88 pixels), front, side, back and the widest frame of the attack, and three times enlarged."""
import sys; O_ = sys.argv[1]; sys.argv = sys.argv[:1]
from tx_look import *
O = Path(O_); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15); V = [('Standing', 0, 0), ('Standing', 0, -90), ('Standing', 0, 180), ('Standing', 0, 90), ('Attack', .5, 0), ('Jog', .083, 45), ('Hit', .3, 20), ('Dead', 0, -60)]; g = G('', GL / 'mm7_m438.glb'); T = {c: mats(g, c)[0] for c in ('Standing', 'Attack', 'Jog', 'Hit', 'Dead')}
for lod, px, k in ((1, 550, 1), (2, 220, 2), (3, 88, 4)):
    z = round(px * 1.25); cw = z * k; im = Image.new('RGB', (cw * 4, (cw * 2 + 20) * 2), (24, 26, 30)); dr = ImageDraw.Draw(im); num = []
    for i, (c, s, az) in enumerate(V):
        f = int(np.abs(T[c] - s).argmin()); ce = np.array([0, 0, 900.]) if c != 'Dead' else np.array([0, 0, 200.]); el = 0 if c != 'Dead' else -35; P2 = [Model(c, f, 'a', lod=l).shot(az, el, ce, 1850 * 1.25, z) for l in (0, lod)]; a, b = (np.asarray(p_, float) for p_ in P2); bg = a[0, 0]; ma, mb = (np.abs(q - bg).sum(2) > 24 for q in (a, b)); u = ma | mb; num.append(((ma & mb).sum() / u.sum(), np.abs(a - b)[u].mean(), a[ma].mean(), b[mb].mean()))
        x, y = i % 4 * cw, i // 4 * (cw * 2 + 20)
        for r, p_ in enumerate(P2): im.paste(p_.resize((cw, cw), 0), (x, y + r * cw + 20))
        dr.text((x + 4, y + 2), f'{c} {s} az {az}: top near model, below LOD{lod}, {px} px x{k}', fill=(255, 220, 120), font=fo)
    n = np.array(num); im.save(O / f'far_LOD{lod}.png'); print(f'LOD{lod}: outline overlap least {n[:, 0].min():.3f} mean {n[:, 0].mean():.3f}; mean colour difference {n[:, 1].mean():.1f}, largest {n[:, 1].max():.1f} of 255; brightness near {n[:, 2].mean():.1f} far {n[:, 3].mean():.1f}')
