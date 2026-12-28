"""tx_export.py [--ready]: painted near model. Nodes, skin, clips byte for byte from export/ (clay.py's source), near mesh of shape3.py (points, triangles and UVs per corner), three tiers through one cloth region mask and Astra's accepted ramps.
Far levels and shadow meshes come from far3.py (work/far); --near leaves them out. Output work/cand/painted/*.glb; --ready copies them to ready/ with sums."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from tx import *
import struct, copy, shutil, hashlib
EXT = 'KHR_materials_variants'; TX = P / 'textures_claude' if not BEFORE else W / 'film/before_maps'; OD = W / ('cand/painted' if not BEFORE else 'film/before_glb'); OD.mkdir(parents=True, exist_ok=True); RG = [.003, .40]
def ramp0(t):
    x = np.linspace(*RG, 16)[:, None]; c = x * dict(a=[1.32, .93, .49], b=[1., .996, .98], c=[.22, .215, .23])[t]
    if t == 'a': c[:3] *= [.75, 1.05, 1.]
    if t == 'b': c = (.102 + x * 1.18) * [1., .996, .98]; c[0] = [.035, .035, .034]
    if t == 'c': c = c + np.clip(x - .081, 0, .082) * .77
    return dict(range=RG, colors=c.clip(0, 1).tolist())
def ramp(t): r = json.loads(json.dumps(ramp0(t))); g = json.loads((Path(__file__).parent / 'tune.json').read_text())['tier_gain'][t]; r['colors'] = [[round(min(c * q, 1.), 5) for c, q in zip(x, g)] for x in r['colors']]; return r          # measured in the game beside the original sprite (gamelum.py)
def unfold(g, u, t=7726, nb=7857):
    """one sharp triangle at the hole in the right thigh is folded over its neighbours in the texture (a pale spike in the blood); it now mirrors the neighbour with which it shares its long edge"""
    uv = u['uv'].copy(); v, f = g['v'], g['f'].astype(int); a, b = (int(np.flatnonzero(u['fid'] == k)[0]) for k in (t, nb)); near = lambda p: np.linalg.norm(v[f[nb]] - p, axis=1); D = np.array([near(v[k]) for k in f[t]]); on = D.min(1) < 1e-5; assert on.sum() == 2; free = int(np.flatnonzero(~on)[0]); p, q = (int(k) for k in np.flatnonzero(on)); ip, iq = D[p].argmin(), D[q].argmin(); P0, P1 = v[f[t][p]], v[f[t][q]]; far = 3 - ip - iq; e = P1 - P0; w = v[f[t][free]] - P0; along = w @ e / (e @ e); hgt = np.linalg.norm(w - along * e); w2 = v[f[nb][far]] - P0; al2 = w2 @ e / (e @ e); h2 = np.linalg.norm(w2 - al2 * e); U0, U1, U2 = uv[b][ip], uv[b][iq], uv[b][far]; perp = (U2 - U0 - al2 * (U1 - U0)) / h2; uv[a][p], uv[a][q], uv[a][free] = U0, U1, U0 + along * (U1 - U0) + perp * hgt; return uv
def whole(v, n, f, name):
    """normals of length 0 (faces of a thin sheet cancel at a shared point) get one from their own faces, or that of the largest face where these cancel too, or a neighbour's where no face has area; all other normals stay as they are"""
    n = n.copy(); bad = np.flatnonzero(~(np.abs(np.linalg.norm(n, axis=1) - 1) < .02)); f = f.reshape(-1, 3); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).astype(float); ar = np.linalg.norm(fn, axis=1); how = [0, 0, 0]; left = []
    for k in bad:
        q = np.flatnonzero((f == k).any(1)); s = fn[q].sum(0); l = np.linalg.norm(s)
        if l > .2 * ar[q].sum() and l > 1e-12: n[k] = s / l; how[0] += 1
        elif len(q) and ar[q].max() > 1e-12: b = q[ar[q].argmax()]; n[k] = fn[b] / ar[b]; how[1] += 1
        else: left.append(k)
    ok = np.setdiff1d(np.unique(f), left)
    for k in left: n[k] = n[ok[np.linalg.norm(v[ok] - v[k], axis=1).argmin()]]; how[2] += 1
    if len(bad): print(f'  {name}: {len(bad)} normals of length 0 renewed: from own faces {how[0]}, from the largest face {how[1]}, from a neighbour {how[2]}')
    return n
def single(v, f, name):
    """rows of f without the second copy of a face that is there twice with the same winding"""
    q = np.unique(np.asarray(v @ C, 'f4').round(6), axis=0, return_inverse=True)[1].ravel()[f]; r = np.array([np.roll(t, -t.argmin()) for t in q]); k = np.sort(np.unique(r, axis=0, return_index=True)[1])
    if len(k) < len(f): print(f'  {name}: {len(f) - len(k)} doubled faces taken out')
    return k
def write(src, npz, path, sheets, actor):
    o = G('', src); g = np.load(npz); d = copy.deepcopy(o.j); used = set(); out = bytearray(); bv, ac = [], []; [used.update((s['input'], s['output'])) for an in d.get('animations', []) for s in an['samplers']]
    if actor: used.add(d['skins'][0]['inverseBindMatrices'])
    mp = {}
    def view(raw): out.extend(bytes(-len(out) % 4)); bv.append(dict(buffer=0, byteOffset=len(out), byteLength=len(raw))); out.extend(raw); return len(bv) - 1
    for i in sorted(used): a = dict(d['accessors'][i]); v = d['bufferViews'][a['bufferView']]; s = v.get('byteOffset', 0); a['bufferView'] = view(o.b[s:s + v['byteLength']]); mp[i] = len(ac); ac.append(a)
    for an in d.get('animations', []):
        for s in an['samplers']: s['input'] = mp[s['input']]; s['output'] = mp[s['output']]
    if actor: d['skins'][0]['inverseBindMatrices'] = mp[d['skins'][0]['inverseBindMatrices']]
    def acc(x, kind, t, ct):
        a = np.ascontiguousarray(x, t); r = dict(componentType=ct, type=kind, count=len(a), bufferView=view(a.tobytes()))
        if kind in ('VEC3', 'SCALAR'): b = a.reshape(len(a), -1); r.update(min=b.min(0).tolist(), max=b.max(0).tolist())
        ac.append(r); return len(ac) - 1
    [d.pop(k, None) for k in ('images', 'textures', 'samplers', 'materials', 'extensions', 'extensionsUsed')]; d.update(images=[], textures=[], materials=[])
    if actor: d.update(extensionsUsed=[EXT], extensions={EXT: dict(variants=[dict(name='m438_' + k) for k in 'abc'])})
    def tex(key): d['images'].append(dict(name=key, mimeType='image/png', bufferView=view((TX / f'{key}.png').read_bytes()))); d['textures'].append(dict(source=len(d['images']) - 1)); return dict(index=len(d['textures']) - 1)
    prims = []
    for name, lab in sheets:
        c = dict(pbrMetallicRoughness=dict(baseColorTexture=tex(lab + '_Base'), metallicFactor=0, roughnessFactor=1, metallicRoughnessTexture=tex(lab + '_ORM')), normalTexture=tex(lab + '_Normal')); m0 = len(d['materials'])
        if actor: mk = tex(lab + '_Mask'); [d['materials'].append(dict(name=f'{lab}_{t}', extras=dict(openyamm_specular_mask=True, openyamm_region_mask=mk, openyamm_region_ramps=[ramp(t)]), **c)) for t in 'abc']
        else: d['materials'].append(dict(name=lab, extras=dict(openyamm_specular_mask=True), **c))      # the red channel of the ORM picture is the strength of the gloss; without this mark the engine gives every texel full gloss
        sh_ = np.flatnonzero(g['sheet'] == ('Head', 'Body', 'Club').index(name)); uv_ = g['uv'][sh_]; f = g['f'].astype(int)[sh_]; rows, idx = np.unique(np.c_[f.ravel(), uv_.reshape(-1, 2)], axis=0, return_inverse=True); i = rows[:, 0].astype(int); pv, nv = g['v'][i], unit(g['n'][i]); idx = idx.ravel()
        if name == 'Club': x = dict(np.load(F2 / 'collar.npz')); y_ = x['v'][:, 1:2] * 1000; ss_ = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1)); x['v'] = x['v'] * np.where([1, 0, 1], 1 + .17 * ss_(-70, -165, y_) * ss_(-262, -225, y_), 1); idx = np.r_[idx, x['f'].ravel() + len(rows)]; pv, nv = np.vstack([pv, x['v']]), np.vstack([nv, x['n']]); rows = np.vstack([rows, np.c_[np.zeros(len(x['uv'])), x['uv']]])      # tx_collar.py
        nv = whole(pv, nv, idx, name)
        at = dict(POSITION=acc(pv @ C, 'VEC3', 'f4', 5126), NORMAL=acc(nv @ C, 'VEC3', 'f4', 5126), TEXCOORD_0=acc(rows[:, 1:], 'VEC2', 'f4', 5126))
        if actor: at.update(JOINTS_0=acc(g['j'][i], 'VEC4', 'u1', 5121), WEIGHTS_0=acc(g['w'][i], 'VEC4', 'f4', 5126))
        p = dict(attributes=at, material=m0, indices=acc(idx.ravel(), 'SCALAR', 'u2', 5123))
        if actor: p['extensions'] = {EXT: dict(mappings=[dict(material=m0 + k, variants=[k]) for k in range(3)])}
        prims.append(p)
    base = o.j['meshes'][0]['name']; meshes = [dict(name=base, primitives=prims)]; far = [] if '--near' in sys.argv else [(f'_LOD{k}', ('FarBody' if actor else 'FarArm') + str(k), True) for k in (1, 2, 3)] + ([(('' if not k else f'_LOD{k}') + '_Shadow', f'Shadow{k}', False) for k in range(4)] if actor else [])          # far3.py
    for suf, key, col in far:
        q = np.load(W / f'far/{key}.npz'); f = q['f'].astype(int); kf = single(q['v'], f, key); f = f[kf]; m0 = len(d['materials'])
        if col: rows, idx = np.unique(np.c_[f.ravel(), q['uv'][kf].reshape(-1, 2)], axis=0, return_inverse=True); i = rows[:, 0].astype(int); idx = idx.ravel()
        else: i = np.arange(len(q['v'])); idx = f.ravel()
        at = dict(POSITION=acc(q['v'][i] @ C, 'VEC3', 'f4', 5126), NORMAL=acc(whole(q['v'][i], unit(q['n'][i]), idx, key) @ C, 'VEC3', 'f4', 5126))
        if col: at['TEXCOORD_0'] = acc(rows[:, 1:], 'VEC2', 'f4', 5126)
        if actor: at.update(JOINTS_0=acc(q['j'][i], 'VEC4', 'u1', 5121), WEIGHTS_0=acc(q['w'][i], 'VEC4', 'f4', 5126))
        if col:
            c = dict(pbrMetallicRoughness=dict(baseColorTexture=tex(key + '_Base'), metallicFactor=0, roughnessFactor=1, metallicRoughnessTexture=tex(key + '_ORM')))
            if actor: mk = tex(key + '_Mask'); [d['materials'].append(dict(name=f'{key}_{t}', extras=dict(openyamm_specular_mask=True, openyamm_region_mask=mk, openyamm_region_ramps=[ramp(t)]), **c)) for t in 'abc']
            else: d['materials'].append(dict(name=key, extras=dict(openyamm_specular_mask=True), **c))
        else: d['materials'].append(dict(name=key))
        r = dict(attributes=at, material=m0, indices=acc(idx, 'SCALAR', 'u2', 5123))
        if actor and col: r['extensions'] = {EXT: dict(mappings=[dict(material=m0 + k, variants=[k]) for k in range(3)])}
        meshes.append(dict(name=base + suf, primitives=[r]))
    if far: meshes[0]['extras'] = dict(openyamm_lods=[1, 2, 3], **(dict(openyamm_shadow_lods=[4, 5, 6, 7]) if actor else {}))
    d.update(meshes=meshes, accessors=ac, bufferViews=bv); out.extend(bytes(-len(out) % 4)); d['buffers'] = [dict(byteLength=len(out))]; js = json.dumps(d, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(js) + len(out), len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out)
    n = G('', path); same = all(np.array_equal(o.acc(a[k]), n.acc(b[k])) for x, y in zip(o.j.get('animations', []), n.j.get('animations', [])) for a, b in zip(x['samplers'], y['samplers']) for k in ('input', 'output')); print(path, [sum(ac[p['indices']]['count'] // 3 for p in m['primitives']) for m in meshes], sum(ac[p['indices']]['count'] // 3 for p in prims), 'triangles; nodes equal', o.j['nodes'] == n.j['nodes'], '; animation data equal', same)
if __name__ == '__main__':
    write(F2 / 'clay.glb', F2 / 'body3.npz', OD / 'mm7_m438.glb', [('Head', 'Head'), ('Body', 'Body')], True); write(W / 'before_claude/mm7_m438_forearm_astra.glb', F2 / 'club3.npz', OD / 'mm7_m438_forearm_astra.glb', [('Club', 'Arm')], False)
    if '--ready' in sys.argv:
        R = P / 'ready'; [(x.unlink(missing_ok=True), shutil.copyfile(OD / x.name, x)) for x in (R / 'mm7_m438.glb', R / 'mm7_m438_forearm_astra.glb')]; (R / 'sha256.txt').write_text(''.join(f'{hashlib.sha256((R / n).read_bytes()).hexdigest()}  {n}\n' for n in ('mm7_m438.glb', 'mm7_m438_forearm_astra.glb', 'actors_rows.patch'))); print((R / 'sha256.txt').read_text())
