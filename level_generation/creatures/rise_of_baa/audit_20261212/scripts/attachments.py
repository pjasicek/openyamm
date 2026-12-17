#!/usr/bin/env python3
"""Bound attachments (bindings_draft.yml) per audit tier, against what the review viewer GLB shows: a primitive rigid
on the attachment node. Writes audit_20261212/attachments.json: family -> skin -> [[model, node, in_viewer]]."""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
ROB = AUDIT.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402


def chain(e, by):
    out, seen = [e], set()
    while out[-1].get('same_as') in by and out[-1]['same_as'] not in seen:
        seen.add(out[-1]['same_as'])
        out.append(by[out[-1]['same_as']])
    return out


def main():
    data = yaml.safe_load((ROB / 'bindings_draft.yml').read_text())
    by = {e['descriptor']: e for e in data if isinstance(e, dict) and 'descriptor' in e}
    fams = {f['id']: f for f in json.loads((ROB / 'viewer/families.json').read_text())['families']}
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    res = {}
    for fam, e in inv.items():
        stem = fams[fam]['stem']
        for mi, mod in enumerate(e['models']):
            skins = [t.get('skin') for t in fams[fam]['tiers']]
            skin = next((s for s in skins if s and (mod['id'] == s or mod['id'].startswith(s + '_'))), None)
            skin = skin or skins[min(mi, len(skins) - 1)]
            cands = [x for x in by.values() if str(x.get('model', '')).split('/')[-1].startswith((f'{stem}.', f'{stem}_'))]
            pick = [x for x in cands if x.get('skin') == skin] or cands
            att = []
            if pick:
                for x in chain(pick[0], by):
                    if 'attachments' in x:
                        att = x['attachments']
                        break
            glb = Glb(REPO / e['viewer'] / mod['url'])
            m = Model(glb)
            names = [n.get('name', '') for n in glb.json['nodes']]
            rigid = set()
            for p in m.primitives:
                if p['skinned'] and np.all(p['weights'].max(1) > 0.999):
                    js = set(p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)].tolist())
                    if len(js) == 1:
                        rigid.add(names[m.joints[js.pop()]])
            rows = [[a['model'], a['node'], a['node'] in rigid] for a in att]
            res.setdefault(fam, {})[mod['id']] = rows
            if rows:
                print(fam, mod['id'], rows)
    (AUDIT / 'attachments.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
