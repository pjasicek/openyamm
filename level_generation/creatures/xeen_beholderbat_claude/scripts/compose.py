#!/usr/bin/env python3
"""Beholder Bat texture set, painted procedurally from each texel's rest-pose 3D position (no Meshy paint): the model
is hand-built, so every feature is placed exactly where the geometry has it. Colours follow Darkside picture 18
(sprites/dark/018.mon): lemon-yellow sclera with red veins, a blue iris with a dark rim and a black pupil, a wet
highlight up and to the viewer's left, a dark red muscular cap, red wing bones, black membranes with a red edge.
Painted at 4K (work/uv3d.npz rasterised), downsampled once to 2K; grade, procedural keep and gutter fill follow in
scripts/build_runtime.sh. Run after scripts/dump_uv3d.py and scripts/bake_ao.py.

Writes textures/:
  beholderbat_basecolor.png      2K base colour
  beholderbat_height.png         2K 16-bit height (cap striations, membrane wrinkles, bone rings, raised veins) for
                                 scripts/bake_normal.py
  beholderbat_mr_1k.png          R specular mask (the two eyes: wet; openyamm_specular_mask), G roughness, B 0
  beholderbat_region_mask.png    1K RGBA: R red flesh (cap, shoulder curls, bones, lids), G membrane, B sclera (veins
                                 excluded), A iris; padded into the gutters. Pupils, highlights and the small eye's white
                                 are in no channel.
  beholderbat_material_classes.png  1K labels = part ids (1 eye, 2 cap, 3 small eye, 4 lids, 5 bones, 6 membrane,
                                 7 shoulder), plus 8 = the eyes' procedural texels kept after the grade
work/keep_2k.npy                 bool 2K mask: texels keep_procedural.py restores after the grade (iris, pupil, highlight)"""
import sys, json, math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as RAS   # noqa: E402  (rasterise)

N4, N2 = 4096, 2048
RAS.SIZE = N4
OUT = ROOT / 'textures'; OUT.mkdir(exist_ok=True)
G = json.load(open(ROOT / 'work/geometry.json'))
R = G['R']; C0 = np.array(G['C0'])
rng = np.random.default_rng(18)

data = np.load(ROOT / 'work/uv3d.npz')
CACHE = ROOT / 'work/raster_4k.npz'
if CACHE.exists() and CACHE.stat().st_mtime > (ROOT / 'work/uv3d.npz').stat().st_mtime:
    _c = np.load(CACHE); tri_map, xyz = _c['tri'], _c['xyz']
else:
    tri_map, xyz = RAS.rasterise(data, values=np.arange(len(data['part'])))
    np.savez(CACHE, tri=tri_map, xyz=xyz)
valid = tri_map >= 0
part = np.where(valid, data['part'][np.maximum(tri_map, 0)], 0)
print('RASTER', {int(k): int(v) for k, v in zip(*np.unique(part, return_counts=True))})

col = np.zeros((N4, N4, 3), np.float32)
height = np.full((N4, N4), 0.5, np.float32)
rough = np.full((N4, N4), 0.6, np.float32)
spec = np.zeros((N4, N4), np.float32)
region = np.zeros((N4, N4, 4), np.float32)
keep = np.zeros((N4, N4), bool)


def ss(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (np.asarray(b, np.float32) - a) * t[..., None]


def srgb(c):
    return np.array(c, np.float32) / 255.0


def vnoise3(p, scale, seed):
    """Smooth value noise in 3D (trilinear on a hashed lattice), values 0..1."""
    q = p * scale
    i = np.floor(q).astype(np.int64); f = q - i
    f = f * f * (3 - 2 * f)

    def h(ix, iy, iz):
        v = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
        v = (v ^ (v >> 13)) * 1274126177
        return ((v ^ (v >> 16)) & 0xFFFF).astype(np.float32) / 65535.0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * h(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
    return out


def fbm(p, scale, seed, octaves=3):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise3(p, scale * 2 ** o, seed + o); tot += a; a *= 0.5
    return s / tot


# ------------------------------------------------------------------ big eyeball (part 1)
m = part == 1
P = xyz[m]
d = (P - C0); d /= np.linalg.norm(d, axis=1, keepdims=True)
alpha = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1)))         # from the gaze (-Y)
beta = np.arctan2(d[:, 2], d[:, 0])                               # around the gaze; +z up
A_IRIS, A_PUPIL = 31.0, 10.5
sclera = srgb((246, 226, 40))
sclera_shade = srgb((214, 168, 24))
c = np.tile(sclera, (len(P), 1))
# faint warm mottling and a darker, orange limbal shadow just outside the iris
mot = fbm(P, 60, 3)
c = mix(c, srgb((236, 200, 30)), np.clip((mot - 0.45) * 1.6, 0, 1) * 0.6)
c = mix(c, sclera_shade, ss(A_IRIS + 8, A_IRIS + 0.5, alpha) * 0.55)
# veins: random walks from the cap's rim toward the iris, branching
veins = []        # (point (3,), width m)


def grow(u, t, length, width, depth):
    step = 0.0025
    n = int(length / step)
    for k in range(n):
        toward = np.array([0, -1, 0]) - u * (-u[1])
        toward -= u * (toward @ u)
        nt = np.linalg.norm(toward)
        toward = toward / nt if nt > 1e-6 else t
        t = t * 0.8 + toward * 0.12 + rng.normal(0, 0.22, 3)
        t -= u * (t @ u); t /= np.linalg.norm(t)
        u_prev = u
        u = u + t * step / R; u /= np.linalg.norm(u)
        w = width * (1 - 0.75 * k / n)
        for j in range(1, 8):                       # dense samples along the step (no dotted veins)
            q = u_prev + (u - u_prev) * (j / 7); q /= np.linalg.norm(q)
            veins.append((C0 + q * R, w))
        if math.degrees(math.acos(np.clip(-u[1], -1, 1))) < A_IRIS + 2.5:
            break
        if depth < 2 and rng.random() < 0.06:
            side = np.cross(u, t) * rng.choice([-1, 1])
            grow(u.copy(), (t + side * 0.9) / np.linalg.norm(t + side * 0.9), length * (0.35 + 0.3 * rng.random()),
                 w * 0.7, depth + 1)


def theta_max_deg(phi):
    a = abs(phi)
    def s(e0, e1, x):
        t = min(1, max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
    if a <= 55:
        return 44
    if a <= 88:
        return 44 + (112 - 44) * s(55, 88, a)
    if a <= 122:
        return 112 - 40 * s(96, 122, a)
    return 72


starts = []
for k in range(54):                     # along the cap rim, all round
    ph = rng.uniform(-180, 180)
    th = theta_max_deg(ph) - rng.uniform(0, 4)
    starts.append((th, ph, rng.uniform(0.05, 0.12), rng.uniform(0.0024, 0.0040)))
for k in range(14):                     # a few from under the eye (bottom, back)
    starts.append((rng.uniform(130, 165), rng.uniform(-180, 180), rng.uniform(0.04, 0.08), rng.uniform(0.0012, 0.0018)))
for th, ph, length, width in starts:
    t_, p_ = math.radians(th), math.radians(ph)
    u = np.array([math.sin(t_) * math.sin(p_), -math.sin(t_) * math.cos(p_), math.cos(t_)])
    t0 = np.array([0, -1.0, 0]) - u * (-u[1]); t0 -= u * (t0 @ u)
    t0 = t0 / max(np.linalg.norm(t0), 1e-6) if np.linalg.norm(t0) > 1e-6 else np.array([0, 0, -1.0])
    grow(u, t0, length, width, 0)
VP = np.array([v[0] for v in veins]); VW = np.array([v[1] for v in veins])
dist, idx = cKDTree(VP).query(P, k=1)
w = VW[idx]
core = ss(w, w * 0.35, dist)
halo = np.exp(-(dist / (w * 3.5)) ** 2) * 0.45
c = mix(c, srgb((236, 120, 40)), halo)
c = mix(c, srgb((196, 18, 10)), core)
vein_amount = np.clip(core + halo * 0.6, 0, 1)
h = 0.5 + 0.18 * core
# iris
in_iris = alpha < A_IRIS
fib = (0.5 + 0.5 * np.sin(beta * 70 + 3 * fbm(P, 80, 5))) * 0.55 + (0.5 + 0.5 * np.sin(beta * 23 + 1.7)) * 0.45
r_ = alpha / A_IRIS
iris = mix(np.tile(srgb((10, 62, 176)), (len(P), 1)), srgb((70, 150, 238)), fib * ss(0.25, 0.75, r_) * (1 - ss(0.8, 1.0, r_)))
iris = mix(iris, srgb((30, 96, 210)), ss(0.48, 0.38, r_) * 0.7)                        # collarette
iris = mix(iris, srgb((6, 18, 96)), ss(0.80, 0.98, r_))                                 # dark limbal ring
c = np.where(in_iris[:, None], iris, c)
edge = ss(A_IRIS - 0.6, A_IRIS + 0.6, alpha)                                            # soft limbus
c = np.where(((alpha > A_IRIS - 0.6) & (alpha < A_IRIS + 0.6))[:, None], mix(iris, c, edge), c)
pup = alpha < A_PUPIL + 0.5
c = np.where(pup[:, None], mix(np.tile(srgb((4, 4, 10)), (len(P), 1)), c, ss(A_PUPIL - 0.5, A_PUPIL + 0.5, alpha)), c)
h = np.where(in_iris, 0.5 - 0.06 * fib * (1 - r_), h)
# wet highlights: a white spot up and to the viewer's left of the pupil, a faint one opposite
hl_dir = np.array([-math.sin(math.radians(17)) * math.cos(math.radians(45)), -math.cos(math.radians(17)),
                   math.sin(math.radians(17)) * math.sin(math.radians(45))])
hl = np.degrees(np.arccos(np.clip(d @ hl_dir, -1, 1)))
c = mix(c, srgb((250, 252, 255)), ss(5.0, 3.2, hl))
hl2_dir = np.array([math.sin(math.radians(18)) * 0.7, -math.cos(math.radians(18)), -math.sin(math.radians(18)) * 0.7])
hl2 = np.degrees(np.arccos(np.clip(d @ hl2_dir, -1, 1)))
c = mix(c, srgb((150, 200, 250)), ss(2.6, 1.2, hl2) * 0.7)
col[m] = c; height[m] = h; rough[m] = 0.16; spec[m] = 0.85
reg = np.zeros((len(P), 4), np.float32)
reg[:, 2] = (~in_iris) * (1 - vein_amount) * (hl > 5.5)
reg[:, 3] = in_iris * (~pup) * (hl > 5.5)
region[m] = reg
keep[m] = True

# ------------------------------------------------------------------ cap (2) and shoulder curls (7)
for pid in (2, 7):
    m = part == pid
    P = xyz[m]
    d = P - C0; r = np.linalg.norm(d, axis=1); dn = d / r[:, None]
    th = np.degrees(np.arccos(np.clip(dn[:, 2], -1, 1)))
    ph = np.arctan2(dn[:, 0], -dn[:, 1])
    if pid == 2:
        warp = 2.2 * fbm(P, 9, 11)
        stri = 0.5 + 0.5 * np.sin(ph * 46 + warp + th * 0.02)                  # fine meridional fibres
        bund = 0.5 + 0.5 * np.sin(ph * 9 + 0.6 * warp)                         # muscle bundles
        fade = ss(6, 26, th)
        hgt = 0.5 + (0.12 * (stri - 0.5) + 0.22 * (bund - 0.5)) * fade + 0.2 * (fbm(P, 28, 13) - 0.5)
    else:
        # curls: rings round the tube (along the curl), like the knobbly bat bones of the reference
        along = P[:, 2] * 140 + np.abs(P[:, 0]) * 60
        hgt = 0.5 + 0.25 * np.sin(along) + 0.15 * (fbm(P, 30, 17) - 0.5)
        fade = np.ones(len(P))
    base = np.tile(srgb((150, 18, 12)), (len(P), 1))
    c = mix(base, srgb((78, 6, 6)), np.clip(1 - hgt * 1.6, 0, 1) * 0.9)
    c = mix(c, srgb((196, 44, 26)), np.clip((hgt - 0.55) * 2.6, 0, 1))
    c = mix(c, srgb((120, 10, 8)), np.clip((fbm(P, 14, 19) - 0.5) * 1.6, 0, 1) * 0.5)
    inner = (r < R + 0.008) if pid == 2 else np.zeros(len(P), bool)
    c[inner] = srgb((52, 6, 6))
    col[m] = c; height[m] = hgt; rough[m] = 0.5
    region[m] = np.array([1, 0, 0, 0], np.float32)

# ------------------------------------------------------------------ small eye (3) and lids (4)
te = G['top_eye']; tc = np.array(te['centre']); ta = np.array(te['axis']); tr = te['r']
m = part == 3
P = xyz[m]; d = (P - tc); d /= np.linalg.norm(d, axis=1, keepdims=True)
a = np.degrees(np.arccos(np.clip(d @ ta, -1, 1)))
c = np.tile(srgb((238, 226, 212)), (len(P), 1))
c = mix(c, srgb((230, 150, 140)), ss(40, 70, a) * 0.6)
iris = a < 36
c = np.where(iris[:, None], mix(np.tile(srgb((22, 80, 200)), (len(P), 1)), srgb((10, 30, 120)), ss(26, 35, a)), c)
c = np.where((a < 14)[:, None], srgb((6, 6, 12)), c)
up = np.array([0, 0, 1.0]); up -= ta * (up @ ta); up /= np.linalg.norm(up)
right = np.cross(ta, up)
hd = ta * math.cos(math.radians(20)) + (up * 0.7 - right * 0.7) * math.sin(math.radians(20))
c = mix(c, srgb((250, 252, 255)), ss(9, 6, np.degrees(np.arccos(np.clip(d @ hd, -1, 1)))))
col[m] = c; rough[m] = 0.2; spec[m] = 0.7; keep[m] = True
region[m] = 0
m = part == 4
P = xyz[m]
dd = P - tc; dist_axis = dd @ ta
c = mix(np.tile(srgb((176, 52, 40)), (len(P), 1)), srgb((214, 106, 92)), ss(0.0, 0.02, dist_axis) * 0.8)
c = mix(c, srgb((90, 14, 12)), ss(0.006, -0.004, dist_axis))
col[m] = c; rough[m] = 0.45; height[m] = 0.5 + 0.1 * (fbm(P, 90, 23) - 0.5)
region[m] = np.array([1, 0, 0, 0], np.float32)

# ------------------------------------------------------------------ wing bones (5) and membrane (6)
S, Cv, Nv, root = (np.array(G[k]) for k in ('S', 'C', 'N', 'root'))
outline = np.array(G['outline'])
J = G['joints']; B = G['bones']


def wing2d(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0])
    q -= root
    return np.stack([q @ S, q @ Cv], 1), q @ Nv


def seg_dist(p, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


m = part == 6
P = xyz[m]
w2, _ = wing2d(P)
d_edge = np.min(np.stack([seg_dist(w2, outline[i], outline[(i + 1) % len(outline)]) for i in range(len(outline))], 1), 1)
d_bone = np.min(np.stack([seg_dist(w2, J[a], J[b]) for a, b in B.values()], 1), 1)
# trailing edge only gets the red rim (the leading edge is the arm bone already)
lead = np.min(np.stack([seg_dist(w2, J[a], J[b]) for a, b in (('root', 'elbow'), ('elbow', 'wrist'), ('wrist', 'f1'))], 1), 1)
rim = ss(0.008, 0.003, d_edge) * ss(0.006, 0.02, lead)
wr = 0.5 + 0.5 * np.sin(d_bone * 900 + 6 * fbm(P, 22, 29))                       # wrinkles along the bones
noise = fbm(P, 70, 31)
c = np.tile(srgb((30, 24, 26)), (len(P), 1))
c = mix(c, srgb((58, 44, 46)), np.clip(noise - 0.35, 0, 1) * 0.8)
c = mix(c, srgb((16, 12, 14)), (1 - wr) * 0.35 * ss(0.05, 0.01, d_bone))
c = mix(c, srgb((88, 14, 12)), ss(0.016, 0.004, d_bone) * 0.7)                   # red where the skin meets a bone
# faint veins out of the bones
vn = np.abs(np.sin(w2[:, 0] * 95 + 4 * fbm(P, 12, 37)) * np.sin(w2[:, 1] * 60 + 3 * fbm(P, 9, 41)))
c = mix(c, srgb((70, 16, 16)), ss(0.06, 0.0, vn) * 0.45 * ss(0.06, 0.02, d_bone))
c = mix(c, srgb((150, 20, 14)), rim)
col[m] = c; rough[m] = 0.72
height[m] = 0.5 + 0.12 * (wr - 0.5) * ss(0.06, 0.01, d_bone) + 0.1 * (noise - 0.5)
region[m] = np.stack([rim, 1 - rim, 0 * rim, 0 * rim], 1)

m = part == 5
P = xyz[m]
w2, off = wing2d(P)
along = w2[:, 0] * 1.0 + w2[:, 1] * 0.6
rings = 0.5 + 0.5 * np.sin(along * 260 + 2 * fbm(P, 20, 43))
c = mix(np.tile(srgb((156, 20, 12)), (len(P), 1)), srgb((92, 8, 6)), (1 - rings) * 0.55)
c = mix(c, srgb((206, 52, 30)), np.clip(off * 60, 0, 1) * 0.35)                 # the front face a little lighter
col[m] = c; rough[m] = 0.42; height[m] = 0.5 + 0.2 * (rings - 0.5)
region[m] = np.array([1, 0, 0, 0], np.float32)

# ------------------------------------------------------------------ outputs
fill = ~valid
idx = ndimage.distance_transform_edt(fill, return_distances=False, return_indices=True)
col = col[idx[0], idx[1]]; height = height[idx[0], idx[1]]; rough = rough[idx[0], idx[1]]
spec = spec[idx[0], idx[1]]; region = region[idx[0], idx[1]]; partf = part[idx[0], idx[1]]
keepf = keep[idx[0], idx[1]]


def save(arr, path, size, mode=None, bits16=False):
    if bits16:
        im = Image.fromarray(np.clip(arr * 65535 + 0.5, 0, 65535).astype(np.uint16))
        im = im.resize((size, size), Image.BILINEAR) if size != arr.shape[0] else im
        im.save(path); return
    im = Image.fromarray(np.clip(arr * 255 + 0.5, 0, 255).astype(np.uint8), mode)
    if size != arr.shape[0]:
        im = im.resize((size, size), Image.LANCZOS)
    im.save(path, optimize=True)


save(col, OUT / 'beholderbat_basecolor.png', N2)
hh = ndimage.zoom(height, 0.5, order=1)
save(hh, OUT / 'beholderbat_height.png', N2, bits16=True)
mr = np.stack([spec, rough, np.zeros_like(rough)], -1)
save(mr, OUT / 'beholderbat_mr_1k.png', 1024)
chans = [Image.fromarray(np.clip(region[..., i] * 255 + 0.5, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
         for i in range(4)]                       # per channel: an RGBA resize premultiplies by the alpha (iris) channel
Image.merge('RGBA', chans).save(OUT / 'beholderbat_region_mask.png', optimize=True)
cls = np.where(keepf, 8, partf).astype(np.uint8)
Image.fromarray(cls).resize((1024, 1024), Image.NEAREST).save(OUT / 'beholderbat_material_classes.png')
np.save(ROOT / 'work/keep_2k.npy', keepf[::2, ::2] & keepf[1::2, 1::2] & keepf[::2, 1::2] & keepf[1::2, ::2])
guv = data['uv'].copy(); guv[..., 1] = 1 - guv[..., 1]
np.savez(ROOT / 'work/gutter_uv.npz', uv=guv)                  # glTF v-down, for gutter_fill.py
print('VEINS', len(veins), 'samples; COMPOSED')
