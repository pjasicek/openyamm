#!/usr/bin/env python3
"""The audit table's verdict for one grip_audit_gate.py json (held frames only: let-go and hidden frames are left out,
as grip_audit_table.py rules). Prints per clip held/failing frames and the worst held frame's numbers.
Usage: fix_verdict.py <gate json> [<gate json> ...]"""
import json
import sys

RELEASE_CM, DEATH_RELEASE_CM = 10.0, 2.0
for path in sys.argv[1:]:
    r = json.load(open(path))
    held_bad, held_n, out = 0, 0, []
    worst = None
    for clip, c in r['clips'].items():
        dying = any(w in clip.lower() for w in ('death', 'dead', 'die'))
        let_go, n, bad, rel = False, 0, 0, 0
        for fr in c['frames']:
            if fr.get('prop_hidden'):
                continue
            gone = fr.get('no_handle') or fr['offset_cm'] > RELEASE_CM
            let_go |= dying and (gone or fr['offset_cm'] > DEATH_RELEASE_CM)
            if gone or let_go:
                rel += 1
                continue
            n += 1
            if fr['fails']:
                bad += 1
                key = (len(fr['fails']), fr.get('sink_cm', 0), fr.get('depth_cm', 0))
                if worst is None or key > worst[0]:
                    worst = (key, clip, fr)
        held_n += n
        held_bad += bad
        out.append(f'{clip}:{bad}/{n}' + (f'(+{rel} let go)' if rel else ''))
    print(f"{path.split('/')[-1]}: {'PASS' if not held_bad else 'FAIL'} held frames failing {held_bad}/{held_n} | "
          + ' '.join(out))
    if worst:
        _, clip, fr = worst
        th = fr.get('thumb', {})
        print(f"   worst {clip} t {fr['t']} {fr['fails']} off {fr['offset_cm']} depth {fr['depth_cm']} sink "
              f"{fr['sink_cm']} wraps {[fr[f]['wrap_deg'] for f in ('index', 'middle', 'ring', 'little') if f in fr]} "
              f"gaps {[fr[f]['gap_cm'] for f in ('index', 'middle', 'ring', 'little') if f in fr]} thumb "
              f"{min(th.get('gap_cm', 99), th.get('to_fingers_cm', 99))}")
