"""Repack of one tier's body charts (2026-12-11; texture_quality v2: body atlas A 63.1 %, B 62.4 %, C 58.0 % against the
65 % target, because the layouts UV_A/B/C were packed with the head charts in them and the head moved to its own 1K
set, leaving their places empty). The charts keep their shape: each island (triangles joined through shared corners
with the same position and UV) moves rigidly, sparrow (claude_shared/sparrow_pack.py, the uv_atlas.py packer:
continuous rotation, 4 texel gaps) packs them at the largest common scale, and the textures follow: every texel of the
new layout samples the old texture through its island's inverse similarity (nearest island for the gutter, so the
charts continue into it), the normal map's tangent XY turned with the island. One resample (bilinear); the paint is
magnified by the scale (no new blur beyond the bilinear sample).

  plan <t> <export glb>   islands of the body material, sparrow, per-island transforms -> work/repack_<t>.npz
  textures <t>            (on the plan's GLB) textures/pw_<t>_{basecolor,normal_1k,metal_rough_1k}.png -> the same names with _rp (run again
                          after any regrade of the source maps); scripts/tex_pw_<t>.json points the export at them
  apply <t> <in> <out>    the stored transforms on the body material's TEXCOORD_0 of an export GLB (build_runtime_pw.sh,
                          after the export; the island count and the triangles must match the plan)
Options: --seconds 60 --runs 5 (plan)"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

HERE = Path(__file__).resolve().parents[1]; SH = HERE.parent / 'claude_shared'
ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('tier'); ap.add_argument('files', nargs='*')
ap.add_argument('--seconds', type=int, default=60); ap.add_argument('--runs', type=int, default=5)
a = ap.parse_args()
T = a.tier; MAT = f'PlateWoman_{T.upper()}'; PLAN = HERE / f'work/repack_{T}.npz'


def body_prims(g):
    mi = [m.get('name') for m in g.json['materials']].index(MAT)
    return [pr for mesh in g.json['meshes'] for pr in mesh['primitives'] if pr.get('material') == mi]


def islands(g):
    """per body primitive (in order): triangles (M x 3 global corner ids), uv (M x 3 x 2), island label per triangle"""
    tris, uvs, offs = [], [], 0
    for pr in body_prims(g):
        P = g.accessor(pr['attributes']['POSITION']); U = g.accessor(pr['attributes']['TEXCOORD_0'])
        I = g.accessor(pr['indices']).astype(np.int64).reshape(-1, 3)
        tris.append((pr, I, P, U))
    labels = []
    for pr, I, P, U in tris:
        key = np.round(np.c_[P * 1e5, U * 1e6]).astype(np.int64)
        _, vid = np.unique(key, axis=0, return_inverse=True); vid = vid.ravel()
        parent = np.arange(len(I))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        first = {}
        for f, t in enumerate(I):
            for c in t:
                k = vid[c]
                if k in first:
                    ra, rb = find(f), find(first[k])
                    if ra != rb: parent[ra] = rb
                else:
                    first[k] = f
        roots = np.array([find(f) for f in range(len(I))])
        _, lab = np.unique(roots, return_inverse=True)
        labels.append(lab.ravel() + offs); offs += lab.max() + 1
    return tris, labels


def fit(p, q):
    """q = s R p + t (Umeyama, rotation only): (A = s R, t)"""
    mp, mq = p.mean(0), q.mean(0); pc, qc = p - mp, q - mq
    U, S, Vt = np.linalg.svd(qc.T @ pc)
    D = np.diag([1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (pc ** 2).sum()
    return s * R, mq - s * R @ mp


if a.mode == 'plan':
    g = Glb(a.files[0]); tris, labels = islands(g)
    uv = np.concatenate([U[I] for _, I, _, U in tris]); lab = np.concatenate(labels)
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = os.path.join(tmp, 'in.npz'), os.path.join(tmp, 'out.npz')
        np.savez(src, uv=uv.astype(np.float64), island=lab.astype(np.int64))
        out = subprocess.run([str(SH / 'sparrow_venv/py/bin/python'), '-I', str(SH / 'sparrow_pack.py'), src, dst,
                              '--size', '2048', '--sep', '4', '--seconds', str(a.seconds), '--runs', str(a.runs),
                              '--sparrow', str(SH / 'sparrow_venv/bin/sparrow')], capture_output=True, text=True, cwd=tmp)
        print('\n'.join(l for l in out.stdout.splitlines() if l.startswith('SPARROW'))[-1500:])
        if out.returncode: raise SystemExit('sparrow failed: ' + (out.stderr or out.stdout)[-800:])
        res = dict(np.load(dst))
    new = res['uv']; n = lab.max() + 1
    A = np.zeros((n, 2, 2)); t = np.zeros((n, 2)); err = 0.0
    for i in range(n):
        p, q = uv[lab == i].reshape(-1, 2), new[lab == i].reshape(-1, 2)
        A[i], t[i] = fit(p, q); err = max(err, float(np.abs(p @ A[i].T + t[i] - q).max()))
    np.savez(PLAN, lab=lab, A=A, t=t, ntri=len(lab), k=res['k'], src=str(Path(a.files[0]).resolve()))
    print(f'PLAN {T}: {len(lab)} triangles, {n} islands, scale x{np.sqrt(abs(np.linalg.det(A))).mean():.3f}, '
          f'fit error {err * 2048:.3f} px -> {PLAN.name}')
    sys.exit()

D = np.load(PLAN); lab, A, t = D['lab'], D['A'], D['t']

if a.mode == 'apply':
    g = Glb(a.files[0]); tris, labels = islands(g)
    L = np.concatenate(labels)
    assert len(L) == D['ntri'] and (L == lab).all(), 'islands differ from the plan: re-plan'
    off = 0
    for (pr, I, P, U), l in zip(tris, labels):
        V = U.astype(np.float64).copy(); done = np.zeros(len(U), bool)
        for f, tri in enumerate(I):
            for c in tri:
                if not done[c]:
                    V[c] = A[l[f]] @ U[c] + t[l[f]]; done[c] = True
        pr['attributes']['TEXCOORD_0'] = g.append_accessor(V.astype(np.float32), 'VEC2')
    g.write(a.files[1]); print(f'REPACK {T}: {len(L)} body triangles in {A.shape[0]} islands moved -> {a.files[1]}')
    sys.exit()

if a.mode == 'textures':
    # the new layout's triangles with their island: from the GLB the plan was made on
    g = Glb(str(D['src'])); tris, labels = islands(g); L = np.concatenate(labels)
    assert len(L) == D['ntri'] and (L == lab).all(), 'islands differ from the plan'
    old = np.concatenate([U[I] for _, I, _, U in tris]).astype(np.float64)
    new = np.einsum('mij,mkj->mki', A[lab], old) + t[lab][:, None, :]
    inv = np.linalg.inv(A); ang = np.arctan2(A[:, 1, 0], A[:, 0, 0])
    cfg = json.loads((HERE / f'scripts/tex_pw_{T}.json').read_text())
    for kind, name in (('base', f'pw_{T}_basecolor.png'), ('normal', f'pw_{T}_normal_1k.png'),
                       ('orm', f'pw_{T}_metal_rough_1k.png')):
        img = np.asarray(Image.open(HERE / 'textures' / name).convert('RGB')).astype(np.float32)
        H, W = img.shape[:2]
        im = Image.new('I', (W, H)); dr = ImageDraw.Draw(im)
        for f in range(len(new)):
            dr.polygon([(float(u * W), float(v * H)) for u, v in new[f]], fill=int(lab[f]) + 1)
        isl = np.asarray(im).astype(np.int64) - 1; cov = isl >= 0
        _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
        isl = isl[iy, ix]
        yy, xx = np.mgrid[0:H, 0:W]; q = np.stack([(xx + 0.5) / W, (yy + 0.5) / H], -1)
        p = np.einsum('hwij,hwj->hwi', inv[isl], q - t[isl])
        cx, cy = p[..., 0] * W - 0.5, p[..., 1] * H - 0.5
        out = np.dstack([ndimage.map_coordinates(img[..., k], [cy, cx], order=1, mode='nearest') for k in range(3)])
        if kind == 'normal':  # tangent XY (x along +u, y against +v) turned with the island
            x, y = out[..., 0] / 127.5 - 1, out[..., 1] / 127.5 - 1
            c, s = np.cos(ang[isl]), np.sin(ang[isl])
            au, av = x, -y
            nu, nv = c * au - s * av, s * au + c * av
            out[..., 0], out[..., 1] = (nu + 1) * 127.5, (-nv + 1) * 127.5
        rp = name.replace('.png', '_rp.png').replace('_1k_rp', '_rp_1k')
        Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(HERE / 'textures' / rp)
        print(f'TEXTURE {kind} {W}px -> textures/{rp}: charts cover {cov.mean() * 100:.1f} %')
    for m in cfg['materials']:
        if m.get('head'): continue
        m['base'] = f'textures/pw_{T}_basecolor_rp.png'; m['normal'] = f'textures/pw_{T}_normal_rp_1k.png'
        m['orm'] = f'textures/pw_{T}_metal_rough_rp_1k.png'
    (HERE / f'scripts/tex_pw_{T}.json').write_text(json.dumps(cfg, indent=1))
    print(f'CONFIG scripts/tex_pw_{T}.json -> the _rp maps')
