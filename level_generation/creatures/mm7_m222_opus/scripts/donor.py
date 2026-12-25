"""Step 2b: samples candidate donors' clips at 30 fps as world matrices in Blender axes on one common joint list -> work/donor.npz
(keys '<rig>/<clip>|R', '|p', '|t'). Keys are resampled with monotone cubic curves (clips_mm9.pchip). Run with claude_shared/gltf_venv."""
import re, sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
HERE = Path(__file__).resolve(); P = HERE.parents[1]; R = HERE.parents[4]
sys.argv = sys.argv[:1]; sys.path.insert(0, str(R / 'level_generation/creatures/mm6_gua_rebuild_claude/scripts'))
import clips_mm9 as cm
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
NAMES = ['Bip01 ' + x for x in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')] + [f'Bip01 {s} {x}' for s in 'LR' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')]
import json; WANT = {k: tuple(v) for k, v in json.loads((P / 'work/donor_clips.json').read_text())['want'].items()}      # rig: beginnings of the clip names (kept out of git)
def rot(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
out = {'names': np.array(NAMES)}
for rig, want in WANT.items():
    g = GLTF2().load(str(R / f'anim_library/rigs/{rig}.glb')); N = g.nodes; par = {c: i for i, n in enumerate(N) for c in n.children or []}; js = list(g.skins[0].joints); nm = {re.sub(r'^(.*) (Pelvis|Spine\d?|Neck|Head|[LR] \w+)$', r'Bip01 \2', n.name or ''): j for j, n in enumerate(N)}; [nm.setdefault(f'Bip01 {s_} Toe0', nm.get(f'Bip01 {s_} Toe1')) for s_ in 'LR']
    if 'Bip01 Spine' not in nm: nm['Bip01 Spine'], nm['Bip01 Spine1'], nm['Bip01 Spine2'] = nm['Bip01 Spine1'], nm['Bip01 Spine2'], nm['Bip01 Spine3']
    if 'Bip01 Pelvis' not in nm: nm['Bip01 Pelvis'], nm['Bip01 Spine'], nm['Bip01 Spine1'] = nm['Bip01 Spine'], nm['Bip01 Spine1'], nm['Bip01 Spine2']      # a rig whose first spine bone is the pelvis
    use = [nm.get(n, nm['Bip01 Spine2'] if n == 'Bip01 Neck' else None) for n in NAMES]; miss = [n for n, j in zip(NAMES, use) if j is None]; print('SKIPPED', rig, miss) if miss else 0
    if miss: continue
    ib = cm.read(g, g.skins[0].inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1); bw = {j: m for j, m in zip(js, np.linalg.inv(ib))}
    def bindw(j):                                          # joints that carry no skin: from their parent's bind and their own rest
        if j not in bw: m = np.eye(4); m[:3, :3] = rot(np.array(N[j].rotation or [0, 0, 0, 1.])); m[:3, 3] = N[j].translation or 0; bw[j] = bindw(par[j]) @ m if j in par else m
        return bw[j]
    bind = {j: bindw(j) for j in use}
    out[f'{rig}|bind_p'] = np.array([bind[j][:3, 3] for j in use]) @ C.T; out[f'{rig}|bind_R'] = np.array([C @ bind[j][:3, :3] for j in use]); order = []
    def walk(i): order.append(i); [walk(c) for c in N[i].children or []]
    [walk(i) for i in range(len(N)) if i not in par]
    for a in g.animations:
        if not a.name.startswith(want): continue
        ch = {(c.target.node, c.target.path): (cm.read(g, a.samplers[c.sampler].input)[:, 0], cm.read(g, a.samplers[c.sampler].output)) for c in a.channels}
        dur = max(t[-1] for t, _ in ch.values()); n = max(2, round(dur * 30) + 1); tq = np.linspace(0, dur, n); Rw, pw = {}, {}
        for j in order:
            nd = N[j]; t = np.repeat(np.array(nd.translation or [0, 0, 0.])[None], n, 0); q = np.repeat(np.array(nd.rotation or [0, 0, 0, 1.])[None], n, 0)
            if (j, 'translation') in ch: k, v = ch[(j, 'translation')]; t = cm.pchip(k, v, tq) if len(k) > 1 else np.repeat(v[:1], n, 0)
            if (j, 'rotation') in ch: k, v = ch[(j, 'rotation')]; q = cm.qnorm(cm.pchip(k, cm.quat_continuous(v), tq) if len(k) > 1 else np.repeat(v[:1], n, 0))
            r = rot(q); p = par.get(j)
            if p in Rw: Rw[j] = Rw[p] @ r; pw[j] = pw[p] + np.einsum('nij,nj->ni', Rw[p], t)
            else: Rw[j] = r; pw[j] = t
        k = f'{rig}/{a.name}'; out[k + '|R'] = np.stack([C @ Rw[j] for j in use], 1); out[k + '|p'] = np.stack([pw[j] @ C.T for j in use], 1); out[k + '|t'] = tq
np.savez_compressed(P / 'work/donor.npz', **out); print('donor', len([k for k in out if k.endswith('|t')]), 'clips')
