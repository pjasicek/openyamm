#!/usr/bin/env python3
"""Resolve each audit tier's clips (walking, attack, hit, death, dead) and attack contact time from bindings_draft.yml.

    bindings.py            -> prints, writes audit_20261212/bindings_resolved.json
"""
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
ROB = AUDIT.parent


def find_impact(events, key):
    ev = (events or {}).get(key)
    if isinstance(ev, dict) and 'impact' in ev:
        return float(ev['impact'])
    return None


def resolve(entry, by_name):
    """Merge same_as chain: clips/animation from the referenced descriptor, then overrides."""
    chain = [entry]
    seen = set()
    while chain[-1].get('same_as') and chain[-1]['same_as'] in by_name and chain[-1]['same_as'] not in seen:
        seen.add(chain[-1]['same_as'])
        chain.append(by_name[chain[-1]['same_as']])
    clips, anim_events = {}, {}
    for e in reversed(chain):
        clips.update(e.get('clips') or {})
        clips.update(e.get('clip_overrides') or {})
        anim = e.get('animation') or {}
        anim_events.update((anim.get('events') or {}))
        ov = e.get('animation_overrides') or {}
        anim_events.update(ov.get('events') or {})
    return clips, anim_events


def main():
    data = yaml.safe_load((ROB / 'bindings_draft.yml').read_text())
    entries = data if isinstance(data, list) else data.get('actors', data)
    by_name = {e['descriptor']: e for e in entries if isinstance(e, dict) and 'descriptor' in e}
    fams = {f['id']: f for f in json.loads((ROB / 'viewer/families.json').read_text())['families']}
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    out = {}
    for fam, e in inv.items():
        row = fams[fam]
        stem = row['stem']
        res = {}
        for tier in row.get('tiers', []):
            skin = tier.get('skin')
            cands = [x for x in by_name.values() if str(x.get('model', '')).split('/')[-1].startswith((f'{stem}.', f'{stem}_'))]
            pick = [x for x in cands if x.get('skin') == skin] or [x for x in cands if not x.get('skin')] or cands
            if not pick:
                res[skin] = None
                continue
            clips, events = resolve(pick[0], by_name)
            res[skin] = {'descriptor': pick[0]['descriptor'], 'clips': clips,
                         'impact_melee': find_impact(events, 'attack_melee'),
                         'impact_ranged': find_impact(events, 'attack_ranged')}
        out[fam] = res
        for k, v in res.items():
            print(fam, k, None if v is None else (v['descriptor'], v['clips'].get('walking'),
                                                   v['clips'].get('attack_melee'), v['impact_melee'],
                                                   v['clips'].get('hit'), v['clips'].get('dying')))
    (AUDIT / 'bindings_resolved.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
