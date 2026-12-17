"""The grip audit's verdict on one grip_audit_gate.py JSON, by rise_of_baa/scripts/grip_audit_table.py's rule: frames
where the prop has left the hand (no handle near the palm, or the axis more than 10 cm off) and, in Death/Dead/Die
clips, every frame from the first one where the handle leaves the 2 cm channel are let go; zero-scale frames are hidden;
every other frame is held and must pass. Args: <gate json>"""
import json
import sys

r = json.load(open(sys.argv[1]))
held, released, bad = 0, {}, {}
for clip, c in r['clips'].items():
    dying = any(w in clip.lower() for w in ('death', 'dead', 'die'))
    let_go = False
    for fr in c['frames']:
        if fr.get('prop_hidden'):
            continue
        gone = fr.get('no_handle') or fr['offset_cm'] > 10.0
        let_go |= dying and (gone or fr['offset_cm'] > 2.0)
        if gone or let_go:
            released[clip] = released.get(clip, 0) + 1
            continue
        held += 1
        if fr['fails']:
            bad.setdefault(clip, []).append((fr['t'], fr['fails']))
print('VERDICT', 'PASS' if not bad else 'FAIL', '| held frames', held, '| let go', released,
      '| failing held', {c: (len(v), v[0]) for c, v in bad.items()})
