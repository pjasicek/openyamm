"""Dark paint (user, 28 December): the inside of a hole is dark, not black. holes(...) is called by compose.py after every other step and changes col only (the red channel of the ORM map is the highlight mask, not occlusion: it stays).
Linings: from the rim (`near`) into the depth (`deep`) by the distance to the lining's own open edges, hue of the material. Skull and jaw: the baked shade is the depth. All else: a soft floor per material, paint above twice its height stays.
Faces that look down get no light, so their paint is lighter (`down`, `down_floor`: share added where the normal points straight down).
Settings: tune.json `holes`, sRGB of the brightest channel. After the recipe of mm7_m398."""
import numpy as np
from scipy.spatial import cKDTree
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(X, f, seed): r = np.random.default_rng(seed); return sum(np.sin(X @ v + a) for v, a in zip(r.normal(size=(6, 3)) * f, r.uniform(0, 6.3, 6))) / 2.4
def edges(v, f):
    """points along the open edges of a piece"""
    _, i = np.unique((v * 2e4).round().astype(int), axis=0, return_inverse=True); i = i.ravel(); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); _, inv, n = np.unique(np.sort(i[e], 1), axis=0, return_inverse=True, return_counts=True); e = v[e[n[inv.ravel()] == 1]]
    return (e[:, :1] + (e[:, 1:] - e[:, :1]) * np.linspace(0, 1, 12)[None, :, None]).reshape(-1, 3)
def rings(X):
    """soft rows of mail rings, -1..1: rows one above the other, every second one half a ring on"""
    r = X[:, 2] / .0105; a = np.arctan2(X[:, 0], -(X[:, 1] - .01)) * .085 / .0115; return np.cos(2 * np.pi * r) * .55 + np.cos(2 * np.pi * (a + .5 * np.floor(r + .5))) * .45
def skull(H, col, ao, sk, nor):
    """in place of skull_dark: bone brown where the baked shade is deep"""
    a = ao[sk]; w = 1 - ss(*H['skull_ao'], a); v = H['skull'][0] + (H['skull'][1] - H['skull'][0]) * ss(0, H['skull_ao'][1], a); v = v * (1 + H['down'] * np.maximum(-nor[sk][:, 2], 0)); return col[sk] * (1 - w[:, None]) + np.array(H['hue']['bone']) * v[:, None] / 255 * w[:, None]
def holes(H, which, rig, col, mask, pos, pn, mat, lin, own, ao, nor, MATS):
    down = np.maximum(-nor[..., 2], 0); parts = np.array([str(x) for x in rig['parts']])[rig['part']]
    for lab, (rim, reach, deep, near, hue) in H['lining'].items():
        k = lin & (pn == lab)
        if not k.any(): continue
        X = pos[k]; E = edges(rig['v'], rig['f'][parts == rim])
        if lab in H['front']: E = E[(E[:, 1] < H['front'][lab][0]) & (E[:, 2] > H['front'][lab][1])]
        d = cKDTree(E).query(X, workers=4)[0]; w = np.exp(-(d / reach) ** 1.3); v = (deep + (near - deep) * w) * (1 + .07 * noise(X, 55, 31) + .04 * noise(X, 210, 33)) * (.86 + .14 * ao[k]) * (1 + H['down' if which == 'Head' else 'down_body'] * down[k])
        if lab == 'Lining.coif': v = v * (1 + H['rings'] * rings(X))
        c = np.array(H['hue'][hue]) * v[:, None] / 255
        if lab == 'Lining.coat': t = (ss(*H['throat'][0], X[:, 2]) * (1 - ss(*H['throat'][1], np.abs(X[:, 0]))))[:, None]; c = c * (1 - t) + np.array(H['hue']['mail']) * H['throat'][2] / 255 * t      # the back of its neck opening is seen through the slit of the hood
        if lab == 'Lining.breeches': mask[k] = 1      # the inside of the breeches takes the tier's colour
        col[k] = c; o = own[k]; print(f'{which} {lab}: to {d[o].max() * 1000:.0f} mm from the rim, brightest channel p5/50/95', np.percentile(col[k][o].max(1) * 255, [5, 50, 95]).round().astype(int).tolist())
    for i, n in enumerate(MATS):
        k = (mat == i) & ~lin
        if not (k & own).any(): continue
        f, hue = H['floor'].get(n, H['floor']['else']); f = np.where(np.char.startswith(pn[k], "Bone.") & np.isin(np.array([x[5:9] for x in pn[k]]), ["ribs", "brea", "spin", "blad", "neck"]), H['cage'], f) / 255
        for q, (x, y) in H['part_floor'].items(): f = np.where(np.char.startswith(pn[k], q), (y + (x - y) * ss(-.3, .5, -nor[k][:, 1])) / 255, f)      # front, back
        f = f * (1 + H['down_floor'] * down[k])
        if n == 'mail': f = f * (1 + H['fold'] * (1 - ss(.25, .75, ao[k])))
        c = np.maximum(col[k], 0); m = c.max(1); q = H['soft'].get(n, 4); col[k] = c + ((m ** q + f ** q) ** (1 / q) - m)[:, None] * np.array(H['hue'][hue]); o = own[k]; print(f'{which} {n:9s} brightest channel p1/5/50/95 before', np.percentile(m[o] * 255, [1, 5, 50, 95]).round().astype(int).tolist(), 'after', np.percentile(col[k][o].max(1) * 255, [1, 5, 50, 95]).round().astype(int).tolist())
