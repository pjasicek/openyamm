"""Neck proportions measured like the masters (2026-12-12), on a pose dump (glb_pose_dump_ap.py npz: 'rest', 'lab',
'head', 'pose_*' + its _joints.json; Blender world: z up, front -y; parts 1 skin and gown, 2 hair, 3 eyes, 4 halo,
6 wings) or a master dump (neck_probe_ap.py npz 'co', 'tri', 'tpart', 'thead' + its json's bones).
Rest (landmarks picked on the bind pose):
- crown: top of the hair hood within 3 cm of the midline (halo and wings left out);
- chin: lowest point of the head set's skin within 1 cm of the midline;
- sternal notch: where the skin's midline front profile leaves the neck for the chest (the lowest point of the neck
  front within 2 % of a head height of its deepest point), between the chin and the bust;
- shoulder width: outer deltoid to outer deltoid (per side the skin point farthest from the midline within 9 cm of
  the UpperArm joint, wings left out), the reading taken on the front master;
- neck width: skin span across at mid-neck (half way from the notch to the chin), front view.
Posed frames track the same vertices (the body turns and leans in a clip): head height = |crown - chin|, neck =
|chin - notch|, shoulders = |deltoid L - deltoid R|.
Args: <npz> <joints json> [pose key ...] -> NECKMEASURE lines (rest first)."""
import json, sys
import numpy as np


def vertex_labels(d):
    if 'lab' in d.files:
        return d['lab'], d['head']
    n = len(d['co']); lab = np.full(n, -1); head = np.zeros(n, int)
    for k in range(3):
        lab[d['tri'][:, k]] = d['tpart']
        head[d['tri'][:, k]] |= d['thead']
    return lab, head


def measure_rest(co, lab, head, upperarms):
    ids = np.arange(len(co))
    skin = lab == 1; hair = lab == 2
    floor = co[:, 2].min()
    hm = ids[hair & (np.abs(co[:, 0]) < 0.03)]
    i_crown = hm[np.argmax(co[hm, 2])]; crown = co[i_crown, 2]
    fm = ids[skin & (head > 0) & (np.abs(co[:, 0]) < 0.01)]
    i_chin = fm[np.argmin(co[fm, 2])]; chin = co[i_chin, 2]
    hh = crown - chin
    m = ids[skin & (head == 0) & (np.abs(co[:, 0]) < 0.008) & (co[:, 1] < co[i_chin, 1] + 0.33 * hh)]   # front half of the neck
    step = hh / 80
    rows = np.arange(chin - 0.45 * hh, chin, step)
    prof, pidx = [], []
    for r in rows:
        s = m[(co[m, 2] >= r) & (co[m, 2] < r + step)]
        if len(s):
            k = s[np.argmin(co[s, 1])]; prof.append(co[k, 1]); pidx.append(k)
        else:
            prof.append(np.nan); pidx.append(-1)
    prof = np.array(prof); pidx = np.array(pidx)
    ok = ~np.isnan(prof); rows, prof, pidx = rows[ok], prof[ok], pidx[ok]
    deep = prof.max()
    bust_rows = rows[prof < deep - 0.15 * hh]
    top_bust = bust_rows.max() if len(bust_rows) else rows.min()
    sel = rows > top_bust
    ni = int(np.argmax(np.where(sel, prof, -np.inf)))
    # the neck front can be a vertical column: the notch is its lowest point, where the profile leaves the column
    # (front within 2 % of a head height of the deepest point, walking down from the deepest point without a gap)
    while ni > 0 and sel[ni - 1] and prof[ni - 1] >= prof[ni] - 0.02 * hh and prof[ni - 1] >= prof.max() - 0.02 * hh:
        ni -= 1
    i_notch = int(pidx[ni]); notch = co[i_notch, 2]
    dl = []
    for j in upperarms:
        c = ids[skin & (np.linalg.norm(co - np.array(j), axis=1) < 0.09) & (co[:, 0] * np.sign(j[0]) > 0)]
        dl.append(int(c[np.argmax(np.abs(co[c, 0]))]))
    sw = float(abs(co[dl[0], 0] - co[dl[1], 0]))
    # neck width at mid-neck (half way from the notch to the chin), all skin, front view
    zm = 0.5 * (notch + chin)
    s = skin & (np.abs(co[:, 2] - zm) < step) & (np.abs(co[:, 0]) < 0.6 * hh) & (co[:, 1] > co[i_chin, 1] - 0.02)
    nw = [float(co[s, 0].max() - co[s, 0].min())] if s.sum() > 4 else []
    res = {'floor': floor, 'crown': crown, 'chin': chin, 'notch': notch, 'height': crown - floor, 'head_h': hh,
           'chin_notch_z': chin - notch, 'shoulder_w': sw, 'neck_w_min': min(nw) if nw else None}
    res = {k: (round(float(v), 4) if v is not None else None) for k, v in res.items()}
    res.update(ratios(chin - notch, hh, sw, min(nw) if nw else None, crown - floor))
    return res, {'crown': int(i_crown), 'chin': int(i_chin), 'notch': i_notch, 'deltoid_l': dl[0], 'deltoid_r': dl[1]}


def ratios(neck, hh, sw, nw=None, height=None):
    r = {'r_neck_head': round(neck / hh, 3), 'r_neck_shoulder': round(neck / sw, 3), 'r_head_shoulder': round(hh / sw, 3)}
    if nw: r['r_neckw_shoulder'] = round(nw / sw, 3)
    if height: r['r_neck_height'] = round(neck / height, 4)
    return r


def measure_posed(co, idx):
    d = lambda a, b: float(np.linalg.norm(co[idx[a]] - co[idx[b]]))
    neck, hh, sw = d('chin', 'notch'), d('crown', 'chin'), d('deltoid_l', 'deltoid_r')
    res = {'head_h': round(hh, 4), 'chin_notch': round(neck, 4), 'shoulder_w': round(sw, 4)}
    nz, hz = float(co[idx['chin'], 2] - co[idx['notch'], 2]), float(co[idx['crown'], 2] - co[idx['chin'], 2])
    res.update({'chin_notch_z': round(nz, 4), 'head_h_z': round(hz, 4), 'r_neck_head_z': round(nz / hz, 3)})
    res.update(ratios(neck, hh, sw))
    return res


if __name__ == '__main__':
    d = np.load(sys.argv[1]); J = json.load(open(sys.argv[2]))
    J = J['rest'] if 'rest' in J else {k: v['head'] for k, v in J['bones'].items()}
    lab, head = vertex_labels(d)
    co = d['rest'] if 'rest' in d.files else d['co']
    res, idx = measure_rest(co, lab, head, [J['Bip01 L UpperArm'], J['Bip01 R UpperArm']])
    res['key'] = 'rest'
    print('NECKMEASURE', json.dumps(res))
    print('NECKMEASURE rest_tracked', json.dumps(measure_posed(co, idx)))
    for k in sys.argv[3:]:
        r = measure_posed(d[k], idx); r['key'] = k
        print('NECKMEASURE', json.dumps(r))
