#!/usr/bin/env python3
"""Before/after shots of a family's death panels (audit fix lane F2, 2026-12-12): the close-up audit's own capture
(audit_20261212/scripts/capture.mjs, same viewer, cameras and panel names) on a copy of the audit viewer whose GLBs
carry a fixed build's Death and Dead clips.

    corpse_shots.py <family> <fixed body glb> [--tier <plan tier id> ...] [--move-prop FROM=TO ...] [--tag F2]
                    [--shots death_end_quarter,death_end_right,dead_quarter,dead_right]

  1. audit_20261212/<family>/fix_<tag>/viewer/: a copy of the viewer the audit used (plan.json "viewer"); in every
     tier GLB the Death and Dead animations are replaced by the fixed GLB's (channels mapped by node name). Joints the
     fixed GLB adds (corpse_fix.py sockets) are added with their rest transform; --move-prop FROM=TO moves the
     viewer's merged prop primitives that are rigid on joint FROM onto joint TO (a prop whose binding moved to a
     socket that is FROM's child with an identity rest).
  2. capture.mjs on a plan with only the death panels, into fix_<tag>/after/<tier>/raw/; the audit's own raw shots of
     the same panels are copied to fix_<tag>/before/<tier>/raw/.
  3. fix_<tag>/<tier>_death_before_after.jpg: before row over after row.
The viewer must be served at http://127.0.0.1:<port>/ from the repository root (the audit's server, port 8912).
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROB = HERE.parent
AUDIT = ROB / 'audit_20261212'
REPO = ROB.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402


def append_raw(glb, arr, ctype, kind):
    """Append an integer or float accessor (componentType ctype) of arr; returns its index."""
    data = np.ascontiguousarray(arr).tobytes()
    glb.bin += b'\0' * (-len(glb.bin) % 4)
    views = glb.json.setdefault('bufferViews', [])
    views.append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': len(data)})
    glb.bin += data
    acc = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': len(arr), 'type': kind}
    glb.json['accessors'].append(acc)
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)
    return len(glb.json['accessors']) - 1


def transplant(viewer_path, fixed, moves):
    v = Glb(viewer_path)
    vn = [n.get('name', '') for n in v.json['nodes']]
    fn = [n.get('name', '') for n in fixed.json['nodes']]
    fm = Model(fixed)
    # new joints of the fixed GLB
    fskin = fixed.json['skins'][0]['joints']
    for j in fskin:
        name = fn[j]
        if name in vn:
            continue
        pname = fn[fm.parent[j]]
        node = {k: fixed.json['nodes'][j][k] for k in ('name', 'translation', 'rotation', 'scale')
                if k in fixed.json['nodes'][j]}
        v.json['nodes'].append(node)
        new = len(v.json['nodes']) - 1
        v.json['nodes'][vn.index(pname)].setdefault('children', []).append(new)
        vn.append(name)
        vm = Model(v)
        W = vm.world({})
        for skin in v.json['skins']:
            ibm = v.accessor(skin['inverseBindMatrices']).reshape(-1, 16)
            new_ibm = np.linalg.inv(W[new]).T.reshape(1, 16)
            skin['joints'].append(new)
            skin['inverseBindMatrices'] = v.append_accessor(np.vstack([ibm, new_ibm]), 'MAT4')
        print('  joint added', name, 'under', pname)
    vm = Model(v)
    for mv in moves:
        a, b = mv.split('=')
        skin = v.json['skins'][0]['joints']
        ja, jb = skin.index(vn.index(a)), skin.index(vn.index(b))
        for mesh in v.json['meshes']:
            for prim in mesh['primitives']:
                at = prim['attributes']
                if 'JOINTS_0' not in at:
                    continue
                J = v.accessor(at['JOINTS_0']).astype(np.int64)
                Wt = v.accessor(at['WEIGHTS_0'])
                dom = J[np.arange(len(J)), Wt.argmax(1)]
                if (Wt.max(1) > 0.999).all() and (dom == ja).all():
                    J2 = np.zeros((len(J), 4), np.uint16)
                    J2[:, 0] = jb
                    at['JOINTS_0'] = append_raw(v, J2, 5123, 'VEC4')
                    print('  prop primitive moved', a, '->', b, len(J), 'vertices')
    # Death and Dead from the fixed GLB
    fan = {a.get('name'): a for a in fixed.json['animations']}
    for an in v.json['animations']:
        if an.get('name') not in ('Death', 'Dead') or an['name'] not in fan:
            continue
        src = fan[an['name']]
        samplers, channels = [], []
        for ch in src['channels']:
            name = fn[ch['target']['node']]
            if name not in vn:
                continue
            s = src['samplers'][ch['sampler']]
            ti = fixed.accessor(s['input'])
            to = fixed.accessor(s['output'])
            kind = {1: 'SCALAR', 3: 'VEC3', 4: 'VEC4'}[to.shape[1]]
            samplers.append({'input': v.append_accessor(ti, 'SCALAR'), 'output': v.append_accessor(to, kind),
                             'interpolation': s.get('interpolation', 'LINEAR')})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': vn.index(name),
                                                                       'path': ch['target']['path']}})
        an['samplers'], an['channels'] = samplers, channels
    v.write(viewer_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('family')
    ap.add_argument('fixed')
    ap.add_argument('--tier', action='append', default=[])
    ap.add_argument('--move-prop', action='append', default=[])
    ap.add_argument('--tag', default='F2')
    ap.add_argument('--port', default='8912')
    ap.add_argument('--shots', default='death_end_quarter,death_end_right,dead_quarter,dead_right')
    ap.add_argument('--no-capture', action='store_true')
    a = ap.parse_args()
    fam_dir = AUDIT / a.family
    plan = json.loads((fam_dir / 'plan.json').read_text())
    out = fam_dir / f'fix_{a.tag}'
    vdst = out / 'viewer'
    if vdst.exists():
        shutil.rmtree(vdst)
    src_man = json.loads((REPO / plan['viewer'] / 'manifest.json').read_text())
    keep = {m['url'].split('?')[0] for m in src_man['models']}

    def skip(_d, names):   # other GLBs in the viewer folder (old rounds, debug models) are not copied
        return [x for x in names if x.endswith('.glb') and x not in keep]
    shutil.copytree(REPO / plan['viewer'], vdst, ignore=skip)
    html = (vdst / 'index.html').read_text()
    # the viewer's relative vendor paths (three.js) break one level deeper: make them absolute from the server root
    html = re.sub(r'"(?:\.\./)+mm6_goblin/', '"/level_generation/creatures/mm6_goblin/', html)
    (vdst / 'index.html').write_text(html)
    man = json.loads((vdst / 'manifest.json').read_text())
    fixed = Glb(a.fixed)
    tiers = [t for t in plan['tiers'] if not a.tier or t['id'] in a.tier]
    for t in tiers:
        # the project viewer may have been rebuilt since the audit (a candidate in place of the installed copy)
        stem = re.sub(r'_(installed|candidate)$', '', t['id'])
        mod = next((m for m in man['models'] if m['id'] == t['id']), None) or \
            next(m for m in man['models'] if re.sub(r'_(installed|candidate)$', '', m['id']) == stem)
        print('TIER', t['id'])
        transplant(vdst / mod['url'].split('?')[0], fixed, a.move_prop)
        mod['url'] = mod['url'].split('?')[0] + '?v=fix' + a.tag
        mod['id'] = t['id']   # the capture picks the model by the plan's tier id
    (vdst / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n')
    names = a.shots.split(',')
    sub = {'family': plan['family'], 'viewer': str(vdst.relative_to(REPO)),
           'tiers': [dict(t, shots=[s for s in t['shots'] if s['name'] in names]) for t in tiers]}
    (out / 'plan_death.json').write_text(json.dumps(sub, indent=1) + '\n')
    for t in tiers:
        raw = out / 'after' / t['id'] / 'raw'
        if raw.exists():
            shutil.rmtree(raw)
        b = out / 'before' / t['id'] / 'raw'
        b.mkdir(parents=True, exist_ok=True)
        for n in names:
            src = fam_dir / t['id'] / 'raw' / f'{n}.jpg'
            if src.exists():
                shutil.copy2(src, b / f'{n}.jpg')
    if a.no_capture:
        return 0
    r = subprocess.run(['timeout', '--signal=TERM', '--kill-after=20', '1500', 'node',
                        str(AUDIT / 'scripts/capture.mjs'), str(out / 'plan_death.json'), str(out / 'after'), a.port],
                       cwd=REPO)
    for t in tiers:
        row = []
        for side in ('before', 'after'):
            ims = []
            for n in names:
                p = out / side / t['id'] / 'raw' / f'{n}.jpg'
                ims.append(Image.open(p).resize((400, 400)) if p.exists() else Image.new('RGB', (400, 400)))
            row.append(ims)
        sheet = Image.new('RGB', (400 * len(names), 830), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        for r_, (side, ims) in enumerate(zip(('before', 'after'), row)):
            for c_, im in enumerate(ims):
                sheet.paste(im, (400 * c_, 15 + 415 * r_))
                d.text((400 * c_ + 5, 2 + 415 * r_), f'{side}: {names[c_]}', fill=(255, 255, 255))
        sheet.save(out / f"{t['id']}_death_before_after.jpg", quality=90)
        print('SHEET', out / f"{t['id']}_death_before_after.jpg")
    return r.returncode


if __name__ == '__main__':
    raise SystemExit(main())
