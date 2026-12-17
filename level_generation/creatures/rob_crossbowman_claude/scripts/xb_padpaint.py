"""Crossbowman (lane L6b): tier C's grey fur pads painted as mail where the plates leave them in sight.

Maestro's Marksman (xm1006) shows plates on the shoulders, no cloth pad. The plates (xb_plates.py pltop_*) cover the
pad's top; its front and back edges stay in sight over the chest and the shoulder blades. In tier C's own textures
only (C's variant materials: LOD0/LOD1 base colour and metal-rough, LOD2 and LOD3 far maps), the texels of the pad's
triangles that are grey (saturation < SAT, value > VAL) become mail like the coif's: a clean patch of the coif's mail
(MAIL_SRC in C's head base colour and metal-rough), mirrored into a seamless tile and scaled by the two textures'
texel densities so the rings keep the coif's size, its mean luminance brought to MAIL_LUM (darker than the coif),
with the fur's light and shade kept at a third of its contrast. (Painted plain steel at metallic 1, and then mail at
the coif's own brightness, the pads read as a light cape from behind in the review shots, 2026-12-11.)

Pad triangles: LOD0 body triangles of the tunic (head-split piece 4) above y 1.15 m whose tier C colour is grey (the
fur collar across the back included); far-LOD triangles within NEAR of one of them (their centroids).
Usage: xb_padpaint.py <in glb> <out glb>     Writes review/padpaint/ (before/after crops of each texture)."""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb  # noqa: E402
from l6_head_split import dump_pieces  # noqa: E402
import xb_glbio  # noqa: E402

SAT, VAL = 0.22, 0.30
MAIL_SRC = (390, 160, 454, 224)   # 64 px of clean mail in C's LOD0 head base colour (the coif's back band)
MAIL_LUM = 0.26                   # the pads' mean luminance (the coif's mail is bright white-and-black)
NEAR = {'M154': 0.002, 'M154_LOD1': 0.02, 'M154_LOD2': 0.03, 'M154_LOD3': 0.04}
src, dst = sys.argv[1:3]
g = Glb(src)
doc = g.json
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
vc = variants.index('rob_crossbowman_c')
d = dict(np.load(HERE / 'work' / 'lod0_before.npz'))
pid = dump_pieces(d)
dtree = cKDTree(d['pos'][d['tri']].mean(1))
outdir = HERE / 'review' / 'padpaint'
outdir.mkdir(parents=True, exist_ok=True)


def image(idx):
    bv = doc['bufferViews'][doc['images'][idx]['bufferView']]
    raw = bytes(g.bin[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])
    return Image.open(io.BytesIO(raw))


def put_image(idx, im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    data = buf.getvalue()
    g.bin += b'\0' * (-len(g.bin) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': len(data)})
    g.bin += data
    doc['buffers'][0]['byteLength'] = len(g.bin)
    doc['images'][idx]['bufferView'] = len(doc['bufferViews']) - 1


def c_material(prim):
    for mp in prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
        if vc in mp['variants']:
            return doc['materials'][mp['material']]
    return None


def tris(prim):
    P = np.asarray(g.accessor(prim['attributes']['POSITION']), float)
    UV = np.asarray(g.accessor(prim['attributes']['TEXCOORD_0']), float)
    T = np.asarray(g.accessor(prim['indices'])).astype(np.int64).reshape(-1, 3)
    return P, UV, T


def density(P, UV, T, sel, W, H):
    """Texels per metre over the selected triangles."""
    wa = 0.5 * np.linalg.norm(np.cross(P[T[sel, 1]] - P[T[sel, 0]], P[T[sel, 2]] - P[T[sel, 0]]), axis=1)
    U2 = UV[T[sel]] * [W, H]
    e1, e2 = U2[:, 1] - U2[:, 0], U2[:, 2] - U2[:, 0]
    ta = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    return float(np.sqrt(ta.sum() / wa.sum()))


# the mail source: C's LOD0 head material, its coif (head-split piece 9) for the texel density
head_prim = next(p for p in doc['meshes'][0]['primitives'] if 'Head' in (c_material(p) or {}).get('name', ''))
HM = c_material(head_prim)['pbrMetallicRoughness']
head_base = image(doc['textures'][HM['baseColorTexture']['index']]['source']).convert('RGB')
head_mr = image(doc['textures'][HM['metallicRoughnessTexture']['index']]['source']).convert('RGB')
hP, hUV, hT = tris(head_prim)
_, hnear = dtree.query(hP[hT].mean(1))
HEAD_DENSITY = density(hP, hUV, hT, pid[hnear] == 9, *head_base.size)


def mirrored(im):
    a = np.asarray(im, np.float32) / 255
    top = np.concatenate([a, a[:, ::-1]], 1)
    return np.concatenate([top, top[::-1]], 0)


MAIL_BASE, MAIL_MR = mirrored(head_base.crop(MAIL_SRC)), mirrored(head_mr.crop(MAIL_SRC))
print('PADPAINT mail source', MAIL_SRC, 'head texels/m', round(HEAD_DENSITY, 1))


def mail_tiles(dens):
    n = max(4, int(round(MAIL_BASE.shape[0] * dens / HEAD_DENSITY)))
    rs = [np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((n, n), Image.Resampling.LANCZOS),
                     np.float32) / 255 for t in (MAIL_BASE, MAIL_MR)]
    return rs[0], rs[1]


def clean_tunic():
    # F5 runs on the completed LOD0, including the coif and plates. Transfer its results to the far maps afterwards.
    import texlib
    pr = doc['meshes'][0]['primitives'][0]
    pos, uv, faces = tris(pr)
    distance, near = dtree.query(pos[faces].mean(1))
    tunic = pid[near] == 4
    assert distance.max() < .0001 and tunic.sum() == 1314
    size = 1024
    tri, bary = texlib.raster(uv[faces], size, grow=2)
    q = (tri >= 0) & tunic[tri]
    xyz = (pos[faces[tri[q]]] * bary[q][:, :, None]).sum(1)
    x, y, z = xyz.T
    # The collar meets the back panel high in the middle, falling over the shoulders on either side.
    edge = 1.269 - .037 * np.clip((abs(x) - .07) / .046, 0, 1)
    skirt = (z > .070) & (abs(x) < .113) & (y > .832) & (y < .925)
    back = (z < -.036) & (abs(x) < .152)
    for mapping in pr['extensions']['KHR_materials_variants']['mappings']:
        m = doc['materials'][mapping['material']]
        tier = m['name'].removeprefix('M154_')
        assert tier in ('A', 'B', 'C')
        pbr = m['pbrMetallicRoughness']
        ids = [doc['textures'][v['index']]['source'] for v in
               (pbr['baseColorTexture'], m['extras']['openyamm_region_mask'], pbr['metallicRoughnessTexture'],
                m['normalTexture'])]
        maps = [np.array(image(i)) for i in ids]
        assert all(a.shape[:2] == q.shape for a in maps)
        base, weights, metal, normal = [a[q] for a in maps]
        r, g, b = base[:, :3].astype(float).T
        cloth = ((g > b * 1.5) & (r > b * 1.5) & (g > 53) if tier == 'C'
                 else (b > r * 2.3) & (b > g * 1.5) & (b > 26))

        def transfer(mask, source, target):
            assert source.sum() > 30 and mask.any()
            _, i = cKDTree(xyz[source]).query(target[mask])
            for a in (base, weights, metal, normal):
                a[mask] = a[source][i]

        target = xyz.copy()
        target[:, 0] = -.064 - (x % .032)
        target[:, 1] = .844 + (y % .019)
        donor = skirt & cloth & (x < -.047) & (y < .864)
        if tier == 'C':
            donor &= g > np.percentile(g[donor], 55)
        transfer(skirt & (abs(x) < (.108 if tier == 'C' else .080)), donor, target)
        if tier != 'A':
            # B and C hide the quiver. The original lighting and paint still outlined it.
            end = edge if tier == 'C' else 1.276 - np.maximum(0, abs(x) - .08) * 2.1
            panel = back & (y > .982) & (y < end)
            target[:, 0] = -.045 - (x % .067)
            target[:, 1] = np.minimum(y, 1.233)
            donor = panel & cloth & (x < -.046)
            if tier == 'C':
                donor &= (g > np.percentile(g[donor], 23)) & (weights[:, 0] > 220)
                target[:, 1] = np.minimum(y, 1.174)
            centre = (x > -.034) & (x < .11)
            transfer(panel & (centre | ~cloth), donor, target)
            belt = back & (y > .949) & (y <= .982)
            front = (z > .095) & (y > .938) & (y < .958) & (abs(x) > .052)
            leather = (r > 1.35 * g) & (r > b * 1.2) & (r > 28)
            target[:, 0] = np.where(x < 0, -.078, .078) + x % .03
            target[:, 1] = .94 + (y - .949) * .44
            target[:, 2] = .14
            transfer(belt, front & leather, target)
            if tier == 'B':
                target[:, 1] = .872
                target[:, 2] = -.125
                transfer(back & (y > .919) & (y <= .949) & ~cloth, back & cloth & (y < .91), target)
        if tier == 'C':
            pad = (z < -.03) & (y >= edge) & (abs(x) < .187)
            dens = density(pos, uv, faces, tunic, size, size)
            tb, tm = mail_tiles(dens)
            iy, ix = np.where(q)
            tile = iy[pad] % len(tb), ix[pad] % len(tb)
            base[pad, :3] = np.clip(tb[tile] * (255 * MAIL_LUM / tb.mean()), 0, 255)
            weights[pad, :3] = 0
            metal[pad, 1:3] = tm[tile][:, 1:3] * 255
        print(tier, 'repainted', np.count_nonzero(np.any(maps[0][q] != base, axis=1)))
        for i, a, changed in zip(ids, maps, (base, weights, metal, normal)):
            a[q] = changed
            put_image(i, Image.fromarray(a))


if sys.argv[3:] == ['--tunic']:
    clean_tunic()
    xb_glbio.compact(g)
    g.write(dst)
    sys.exit(0)

pad_centres = None
done = set()
for mesh in doc['meshes']:
    name = mesh.get('name')
    if name not in NEAR:
        continue
    prim = mesh['primitives'][0]
    M = c_material(prim)
    bidx = doc['textures'][M['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    midx = doc['textures'][M['pbrMetallicRoughness']['metallicRoughnessTexture']['index']]['source']
    P, UV, T = tris(prim)
    C = P[T].mean(1)
    base = np.asarray(image(bidx).convert('RGB'), np.float32) / 255
    H, W = base.shape[:2]
    if name == 'M154':
        _, near = dtree.query(C)
        uvc = UV[T].mean(1)
        col = base[np.clip((uvc[:, 1] * H).astype(int), 0, H - 1), np.clip((uvc[:, 0] * W).astype(int), 0, W - 1)]
        mx, mn = col.max(1), col.min(1)
        sat = (mx - mn) / np.maximum(mx, 1e-6)
        sel = (pid[near] == 4) & (C[:, 1] > 1.15) & (sat < SAT) & (mx > VAL)
        pad_centres = cKDTree(C[sel])
    else:
        dist, _ = pad_centres.query(C)
        sel = dist < NEAR[name]
    if (bidx, midx) in done:
        print('PADPAINT', name, 'shares textures already painted;', int(sel.sum()), 'triangles')
        continue
    mask = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(mask)
    for t in T[sel]:
        dr.polygon([(UV[i, 0] * W, UV[i, 1] * H) for i in t], fill=255)
    mask = np.asarray(mask.filter(ImageFilter.MaxFilter(3)), np.float32) / 255 > 0.5
    mx, mn = base.max(2), base.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    paint = mask & (sat < SAT) & (mx > VAL)
    lum = base.mean(2)
    m_l = float(lum[paint].mean()) if paint.any() else 0.5
    shade = np.clip(1.0 + 0.33 * (lum - m_l) / max(m_l, 1e-3), 0.8, 1.15)
    dens = density(P, UV, T, sel, W, H)
    tb, tm = mail_tiles(dens)
    ys_, xs_ = np.nonzero(paint)
    n = tb.shape[0]
    new = base.copy()
    k_lum = MAIL_LUM / max(float(tb.mean()), 1e-3)
    new[ys_, xs_] = tb[ys_ % n, xs_ % n] * (k_lum * shade[ys_, xs_])[:, None]
    print('PADPAINT', name, 'texels/m', round(dens, 1), 'mail tile', n, 'px')
    mr = np.asarray(image(midx).convert('RGB'), np.float32) / 255
    mr2 = mr.copy()
    if mr2.shape[:2] == (H, W):
        mr2[ys_, xs_, 1] = tm[ys_ % n, xs_ % n, 1]
        mr2[ys_, xs_, 2] = tm[ys_ % n, xs_ % n, 2]
    else:
        print('PADPAINT', name, 'metal-rough size differs; left as it is')
    ys, xs = np.nonzero(paint) if paint.any() else (np.array([0]), np.array([0]))
    box = (max(0, xs.min() - 16), max(0, ys.min() - 16), min(W, xs.max() + 16), min(H, ys.max() + 16))
    before = Image.fromarray((base * 255).astype(np.uint8)).crop(box)
    after = Image.fromarray((np.clip(new, 0, 1) * 255).astype(np.uint8))
    sheet = Image.new('RGB', (before.width * 2 + 8, before.height), (30, 30, 30))
    sheet.paste(before, (0, 0))
    sheet.paste(after.crop(box), (before.width + 8, 0))
    sheet.save(outdir / f'{name}_c_before_after.png')
    put_image(bidx, after)
    put_image(midx, Image.fromarray((np.clip(mr2, 0, 1) * 255).astype(np.uint8)))
    # the region mask (extras.openyamm_region_mask: the engine's colour ramps) cleared on the painted texels, so no
    # ramp recolours the steel
    rm = M.get('extras', {}).get('openyamm_region_mask')
    if rm is not None:
        ridx = doc['textures'][rm['index']]['source']
        rim = image(ridx)
        ra = np.asarray(rim).copy()
        if ra.shape[:2] == (H, W):
            if ra.ndim == 2:
                ra[paint] = 0
            else:
                ra[paint, :min(3, ra.shape[2])] = 0
            put_image(ridx, Image.fromarray(ra, rim.mode))
        else:
            print('PADPAINT', name, 'region mask size differs; left as it is')
    done.add((bidx, midx))
    print('PADPAINT', name, int(sel.sum()), 'triangles,', int(paint.sum()), 'texels painted in', W, 'x', H)
xb_glbio.compact(g)
g.write(dst)
print('PADPAINT written', dst)
