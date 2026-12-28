"""shade_check.py: is a material darker in the base colour where it looks down, or under the arms, than elsewhere? Median luminance (final base colour, texels at 2048) per material and part, by the direction of the face in the rest pose (up, side, down) and with open or covered surroundings (AO)."""
import sys
from geo import *
from PIL import Image
import raster, sets
L = np.array([.2126, .7152, .0722]); N = 2048
for which, stem in (('Body', 'm604'), ('Head', 'm604_head'), ('Sword', 'm604_sword')):
    R = raster.load(which, N); own = R['part'] >= 0; z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat'][own]; part = np.array([x.split('.')[0] for x in sets.NAMES])[R['part'][own]]; nz = R['nor'][own][:, 2]
    c = np.asarray(Image.open(P / f'work/maps/{stem}_basecolor.png').convert('RGB').resize((N, N), Image.NEAREST), float)[own] @ L; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N)), float)[own] / 255
    raw = np.load(P / f'work/repaint/paint_{which}.npz')['col'][own] @ L * 255
    for m in range(len(mn)):
        for p in np.unique(part[mat == m]):
            k = (mat == m) & (part == p)
            if k.sum() < 3000: continue
            f = lambda q, a=c: f'{np.median(a[q]):4.0f}' if q.sum() > 400 else '   -'
            print(f'{mn[m]:8s}{p:10s} up {f(k & (nz > .4))} side {f(k & (abs(nz) <= .4))} down {f(k & (nz < -.4))} | open {f(k & (ao > .85))} covered {f(k & (ao < .5))} ({(k & (ao < .5)).sum() / k.sum():.2f}) | painted up {f(k & (nz > .4), raw)} side {f(k & (abs(nz) <= .4), raw)} down {f(k & (nz < -.4), raw)}')
