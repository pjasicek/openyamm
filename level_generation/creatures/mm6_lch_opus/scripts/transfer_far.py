"""lod_repair_claude/scripts/transfer_textures.py (same arguments), but a far texel reads only the same material and side of the body, and never an inner shell (shell.py)."""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t, shell
X = shell.V @ shell.C.T; tree = cKDTree(shell.CEN); keyof = lambda x: '.'.join(x.split('.')[:2]) if x.startswith(('Sleeve', 'Bone', 'Sinew')) else x.split('.')[0]; key = np.array([keyof(x) for x in shell.PN]); vb = np.empty(len(X), object); vb[shell.F.ravel()] = np.repeat(key, 3); vt = cKDTree(X); ids = {n: i for i, n in enumerate(sorted(set(key)))}; HIDE = shell.inner()
CFG = json.loads(Path(os.environ['LCH_FAR']).read_text()) if os.environ.get('LCH_FAR') else {}
if CFG.get('seen'):      # {"part": share}: faces of that part nobody sees from outside (cavity and underside of the boot cuffs) are no source either; they are almost black (scripts/reduce/seen0.py)
    share = np.load(P / 'work/reduce/seen0.npz')['share']
    for n, v in CFG['seen'].items(): k = np.char.startswith(shell.PN.astype(str), n) & (share < v) & ~HIDE; HIDE = HIDE | k; print('UNSEEN', n, int(k.sum()), 'faces are no source')
WANT = []; AT = shell.at_points(keyof)
def pieces(positions, faces):
    v = np.array([ids[x] for x in vb[vt.query(positions)[1]]]) if not WANT else np.array([ids[next((x for x in sorted(q) if not x.startswith('Plug')), 'Plug' if 'Plug' in q else None) or key[0]] for q in AT(positions)]); c = np.array([ids[x] for x in key[tree.query(positions[faces].mean(1))[1]]]); f = v[faces]      # by the corners: the middle of a large far triangle can lie nearer to the plug inside
    return np.where((f[:, 0] == f[:, 1]) & (f[:, 1] == f[:, 2]), f[:, 0], c), v
LOD_DIR = Path(json.loads(Path(os.environ['LCH_FAR']).read_text())['dir']) if os.environ.get('LCH_FAR') else P / 'work/lod'
t.pieces = pieces; read = t.read_glb
def read_glb(path):
    d, b = read(path); b = bytearray(b); node = next(n for n in d['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
    for p in d['meshes'][node['mesh']]['primitives']:
        f = t.source_faces(d, b, p); keep = ~HIDE[tree.query(t.floats(d, b, p['attributes']['POSITION'])[f].mean(1))[1]]; x = f[keep].astype('<u4').tobytes(); b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x))); b.extend(x); d['accessors'].append(dict(bufferView=len(d['bufferViews']) - 1, componentType=5125, count=int(keep.sum()) * 3, type='SCALAR')); p['indices'] = len(d['accessors']) - 1; print('SOURCE triangles', len(f), '->', int(keep.sum()))
    return d, bytes(b)
t.read_glb = read_glb; plain = t.transfer
def transfer(doc, binary, lod0_primitive, lod_primitive, corners, corner_uv, size, *a, **k):
    """The dark face behind the teeth (far_parts.py) has no surface of LOD0 behind it: black-brown, rough, no glow, no tier colour."""
    from PIL import Image
    pics, cover = plain(doc, binary, lod0_primitive, lod_primitive, corners, corner_uv, size, *a, **k); c = t.floats(doc, binary, lod_primitive['attributes']['POSITION'])[corners].mean(1); dark = np.zeros(len(c), bool)
    for f in LOD_DIR.glob('dark_?.npy'): dark |= cKDTree(np.load(f)).query(c)[0] < 1e-5
    if CFG.get('shared'):      # a far triangle is named after its first corner; where that point belongs to a plug as well, the cuff read the black plug: such triangles come from a second bake in which the point is the cuff's
        from scipy.ndimage import binary_dilation
        pos = t.floats(doc, binary, lod_primitive['attributes']['POSITION']); T = pos[corners]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; name = shell.face_parts(AT(pos), corners, n); now = vb[vt.query(pos[corners[:, 0]])[1]]; bad = np.array([bool(x) and not x.startswith('Plug') and str(y).startswith('Plug') for x, y in zip(name, now)]) & ~dark
        if bad.any():
            WANT.append(1); two, _ = plain(doc, binary, lod0_primitive, lod_primitive, corners, corner_uv, size, *a, **k); WANT.clear(); own = np.zeros((size, size), bool); _, x, y, _ = t.rasterize(corner_uv[~bad], size); own[y, x] = 1; m = np.zeros((size, size), bool); _, x, y, _ = t.rasterize(corner_uv[bad], size); m[y, x] = 1; m |= binary_dilation(m, iterations=3) & ~own; print('SHARED', int(bad.sum()), 'triangles', sorted(set(name[bad])), int(m.sum()), 'texels of', size)
            for kind in pics:
                A_, B_ = np.array(pics[kind]), np.array(two[kind]); s_ = A_.shape[0] // size
                if s_ == 1: A_[m] = B_[m]; pics[kind] = Image.fromarray(A_)
                else: raise SystemExit('texture size differs: ' + kind)
    if dark.any():
        N = 1024 if size < 1024 else size; own = np.zeros((size, size), bool); _, x, y, _ = t.rasterize(corner_uv[~dark], size); own[y, x] = 1; m = np.zeros((size, size), bool); _, x, y, _ = t.rasterize(corner_uv[dark], size); m[y, x] = 1
        from scipy.ndimage import binary_dilation
        m |= binary_dilation(m, iterations=2) & ~own; print('DARK', int(dark.sum()), 'triangles', int(m.sum()), 'texels of', size)
        for kind, v in dict(basecolor=(17, 11, 9), mr=(255, 235, 0), mask=(0, 0, 0, 0), normal=(128, 128, 255), emissive=(0, 0, 0)).items():
            if kind in pics: A = np.array(pics[kind]); A[m] = v[:A.shape[2]] if A.ndim == 3 else v[0]; pics[kind] = Image.fromarray(A)
    return pics, cover
if CFG.get('seen'): t.CANDIDATES = 128      # without the unseen faces the next one of the same piece lies further down the list
t.transfer = transfer; t.main()
