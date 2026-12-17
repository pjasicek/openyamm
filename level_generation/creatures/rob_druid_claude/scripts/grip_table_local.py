#!/usr/bin/env python3
"""The grip audit table's verdict (rise_of_baa/scripts/grip_audit_table.py: released frames > 10 cm, or in a death
clip from the first frame off the 2 cm channel, left out) on grip_audit_gate.py JSON files outside grip_audit/runs.
Usage: grip_table_local.py <json> [...]; prints per file: verdict, failing held frames per clip, worst frame."""
import json
import sys

RELEASE_CM, DEATH_RELEASE_CM = 10.0, 2.0
for path in sys.argv[1:]:
    r = json.load(open(path))
    held, released, bad = [], {}, {}
    for clip, c in r['clips'].items():
        dying = any(w in clip.lower() for w in ('death', 'dead', 'die'))
        let_go = False
        for fr in c['frames']:
            if fr.get('prop_hidden'):
                continue
            gone = fr.get('no_handle') or fr['offset_cm'] > RELEASE_CM
            let_go |= dying and (gone or fr['offset_cm'] > DEATH_RELEASE_CM)
            if gone or let_go:
                released[clip] = released.get(clip, 0) + 1
                continue
            held.append((clip, fr))
            if fr['fails']:
                bad.setdefault(clip, []).append((fr['t'], fr['fails'], fr['offset_cm'], fr['sink_cm']))
    print(path, 'PASS' if not bad else 'FAIL', f'held {len(held)} released {released}')
    for clip, rows in bad.items():
        ts = [f"{t:.3f}" for t, _, _, _ in rows]
        print(f'  {clip}: {len(rows)} frames {ts[0]}..{ts[-1]} fails {sorted({f for _, fs, _, _ in rows for f in fs})} '
              f'offset max {max(o for _, _, o, _ in rows):.1f} sink max {max(s for _, _, _, s in rows):.2f}')
    if held:
        print('  max sink', round(max(fr['sink_cm'] for _, fr in held), 2), 'max offset',
              round(max(fr['offset_cm'] for _, fr in held), 2))
