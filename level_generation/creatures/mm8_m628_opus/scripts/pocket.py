"""Pockets of sky inside the silhouette, panel 2 points 6 (hood) and 17 (coat from the feet): front faces drawn flat at 1 mm a pixel, background areas that do not reach the outside, in mm2.
pocket.py <glb|folder|fin> hood|fall|hoodall [picture.png]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, sum as nsum, center_of_mass
from glbpose import load
SET = dict(hood=('Attack', range(20, 33), (-40, -32, -24, -16, -8, 0, 4, 12, 20, 28, 36), (0,), ('Mail', 'Lining.coif', 'Dark', 'Skull', 'Jaw', 'Teeth', 'Bone.spine', 'Coat', 'Lining.coat', 'Bone.ribs', 'Bone.breast', 'Bone.blade', 'Bone.clav'), 'B_Neck', .17),
           fall=('Death', range(9, 27), None, None, ('Coat', 'Lining', 'Breeches', 'Belt', 'Buckle', 'Band', 'Dark', 'Bone.ribs', 'Bone.spine'), 'B_Pelvis', .24))
def cam(f, m, clip, az, el):                              # the camera looks along d; hood: from the front; fall: from the feet, seen along the body's axis on the ground
    a, e = np.radians(az), np.radians(el); d = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)]); x = np.cross(d, [0, 0, 1]); x /= np.linalg.norm(x); return d, x, np.cross(x, d)
def view(v, f, d, x, y, c, rad, px=.001):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f[(n @ d) < 0]; S = int(2 * rad / px); q = np.stack([(v - c) @ x / px + S / 2, S / 2 - (v - c) @ y / px], -1); im = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(im)
    for t in q[f]:
        if (t.max(0) > 0).all() and (t.min(0) < S).all(): dr.polygon([tuple(p) for p in t], fill=1, outline=1)
    return np.array(im)
def disc(m, z=1.127):                                      # trial: a floor of lining across the coat at belt height, face down
    i = np.unique(m.fs('Coat.skirt')); r = m.rest; i = i[(np.abs(r[i, 2] - z) < .008)]; k = {}
    a = np.arctan2(r[i, 0], -(r[i, 1] - .03)); rad = np.hypot(r[i, 0], r[i, 1] - .03)
    for q in np.argsort(rad): k.setdefault(next((x for x in k if abs(np.angle(np.exp(1j * (x - a[q])))) < .08), a[q]), i[q])      # inner layer only
    o = [k[x] for x in sorted(k)]; print('floor of', len(o), 'points'); return np.array([[o[0], o[j + 1], o[j]] for j in range(1, len(o) - 1)])
def main():
    m = load(sys.argv[1]); clip, frames, azs, els, parts, joint, rad = SET[sys.argv[2]]; f = m.fs(*parts); f = np.concatenate([f, disc(m)]) if os.environ.get('DISC') else f; total, worst = 0, []; j = m.nm.index(joint); pics = []
    for fr in frames:
        v, M = m.pose(clip, fr); c = M[joint][:3, 3] if M else m.clip(clip)['p'][fr, j]; c = c + ([0, 0, .06] if sys.argv[2] == 'hood' else [0, 0, 0]); row = []
        for az in azs or (-30, -20, -10, 0, 10, 20, 30):
            for el in els or (6, 15):
                k = view(v, f, *cam(fr, m, clip, az, el), c, rad); l, n = label(k == 0); edge = set(np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]])); a = nsum(k == 0, l, range(1, n + 1)) if n else []; s = [(int(x), i + 1) for i, x in enumerate(a) if i + 1 not in edge and x > 4 and (sys.argv[2] == 'fall' or center_of_mass(l == i + 1)[0] < 225)]; t = sum(x for x, _ in s); row.append(t); total += t
                if t: worst.append((t, fr, az, el, [round(float(z)) for z in center_of_mass(l == max(s)[1])])); pics.append((t, fr, az, el, (k * 160 + (np.isin(l, [i for _, i in s])) * 255).astype('u1')))
        print(f'f{fr}', row, flush=True)
    worst.sort(reverse=True); print('sum mm2', total, 'worst (mm2, frame, azimuth, height, place in the picture row/column)', worst[:6])
    if len(sys.argv) > 3: pics.sort(key=lambda p: -p[0]); Image.fromarray(np.concatenate([p[4] for p in pics[:5]], 1)).save(sys.argv[3]); print('shown', [p[:4] for p in pics[:5]])
if __name__ == '__main__': main()
