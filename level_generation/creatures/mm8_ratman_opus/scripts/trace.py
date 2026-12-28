"""Per-frame numbers of a clip in the installed GLB: trace.py <mm7|mm8> <model> <clip> <weapon node> <weapon glb>. Take the weapon file from the model row in actors.yml (the elf: mm7_m218_spear_opus.glb; mm7_m218_spear.glb is the OLD spear). Metres, model space turned so that x = his left, y = towards the victim, z = up."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
ROOT = Path(__file__).resolve().parents[4]
w, m, clip, wn, wg = sys.argv[1:6]
def load(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n + 8:]
D = ROOT / f'level_generation/creatures/mm8_ratman_opus/export'
j, buf = load(D / f'{m}.glb')
def acc(j, buf, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'VEC2': 2}[a['type']]
    t = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1', 5122: '<i2', 5120: 'i1'}[a['componentType']]; s = np.dtype(t).itemsize * c; st = v.get('byteStride', s); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    r = np.stack([np.frombuffer(buf, t, c, o + k * st) for k in range(a['count'])]).astype(float)
    if a.get('normalized'): r /= {5123: 65535, 5121: 255, 5122: 32767, 5120: 127}[a['componentType']]
    return r
N = j['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; A = next(a for a in j['animations'] if a['name'] == clip)
ch = {(c['target']['node'], c['target']['path']): (acc(j, buf, A['samplers'][c['sampler']]['input'])[:, 0], acc(j, buf, A['samplers'][c['sampler']]['output'])) for c in A['channels']}
T1 = max(v[0].max() for v in ch.values()); times = np.arange(round(T1 * 30) + 1) / 30
def local(i, t):
    n = N[i]; M = np.eye(4)
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    tr, q, s = n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])
    if (i, 'translation') in ch: k, v = ch[i, 'translation']; tr = [np.interp(t, k, v[:, a]) for a in range(3)]
    if (i, 'rotation') in ch: k, v = ch[i, 'rotation']; q = v[0] if len(k) == 1 else Slerp(k, Ro.from_quat(v))(np.clip(t, k[0], k[-1])).as_quat()
    M[:3, :3] = Ro.from_quat(q).as_matrix() * np.array(s); M[:3, 3] = tr; return M
def world(i, t):
    M = local(i, t)
    while i in par: i = par[i]; M = local(i, t) @ M
    return M
name = {n.get('name'): i for i, n in enumerate(N)}
jw, bw = load(D / wg); P = np.vstack([acc(jw, bw, p['attributes']['POSITION']) for me in jw['meshes'] for p in me['primitives']]); ax = np.ptp(P, 0).argmax(); e0, e1 = P[P[:, ax].argmin()], P[P[:, ax].argmax()]
tip, butt = (e0, e1) if (sys.argv[6:] == ['flip']) else (e1, e0)
Y = lambda v: np.array([v[0], v[2], v[1]])        # glTF: x = his left, y up, z forward
out = []
for t in times:
    W = world(name[wn], t); a, b = Y((W @ [*tip, 1])[:3]), Y((W @ [*butt, 1])[:3]); d = (a - b) / np.linalg.norm(a - b)
    out.append(dict(t=round(t, 3), tip=a, butt=b, dir=d, **{k: Y(world(name[x], t)[:3, 3]) for k, x in dict(pelvis='B_Pelvis', head='B_Head', lh='B_L_Hand', rh='B_R_Hand', lf='B_L_Foot', rf='B_R_Foot').items()}))
f = lambda v: ' '.join(f'{x:6.2f}' for x in v)
print(f'{m} {clip}: x = his left, y = towards the victim, z = up (m). off = angle between weapon and straight ahead, side = its sideways part, tipv = speed of the tip (m/s), fwd = its speed towards the victim')
print('fr    t   off  side | tip x y z            | tipv   fwd | pelvis x y z         | head x y z           | left hand x y z      | right hand x y z     | left foot x y z      | right foot x y z')
for i, o in enumerate(out):
    v = (o['tip'] - out[i - 1]['tip']) * 30 if i else np.zeros(3); d = o['dir']
    print(f"{i:2d} {o['t']:5.2f} {np.degrees(np.arccos(np.clip(d[1], -1, 1))):5.0f} {np.degrees(np.arctan2(d[0], d[1])):5.0f} | {f(o['tip'])} | {np.linalg.norm(v):5.1f} {v[1]:5.1f} | " + ' | '.join(f(o[k]) for k in ('pelvis', 'head', 'lh', 'rh', 'lf', 'rf')))
