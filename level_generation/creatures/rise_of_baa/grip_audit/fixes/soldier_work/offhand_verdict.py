#!/usr/bin/env python3
"""Off-hand verdict of a grip_audit_gate.py json, per clip.
Audit rule (grip_audit_table.py's off-hand rows): a frame with the shaft within 10 cm of the palm channel is held
and must pass every check.
With --support <support.json> (support_hand_rob.py), the support-hand rule as well: frames inside a lock window
must pass every check; the frames on the way in and out (shaft within 10 cm, outside the windows) and those where
the shaft is beyond the arm's reach (reach_out_s, the hand opens with its palm towards it) must not have the shaft
over the back of the hand ('back') nor fingers sunk into it ('sink'); open fingers and the offset are expected
there.
Usage: offhand_verdict.py <gate json> [--support <support.json>] [--clips A,B]"""
import argparse
import json

ap = argparse.ArgumentParser()
ap.add_argument('gate')
ap.add_argument('--support')
ap.add_argument('--clips', default='', help='only these clips (the ones this prop is played with)')
a = ap.parse_args()
r = json.load(open(a.gate))
sup = json.load(open(a.support))['clips'] if a.support else {}
tot_bad = tot_held = lock_bad = lock_n = tr_bad = tr_n = 0
for clip, c in r['clips'].items():
    if a.clips and clip not in a.clips.split(','):
        continue
    held = [f for f in c['frames'] if not f.get('no_handle') and not f.get('prop_hidden') and f['offset_cm'] <= 10.0]
    bad = [f for f in held if f['fails']]
    back = [f for f in c['frames'] if 'back' in f.get('fails', [])]
    tot_bad += len(bad)
    tot_held += len(held)
    line = ''
    if clip in sup:
        win = sup[clip]['windows_s']
        out = sup[clip].get('reach_out_s', [])  # inside a window but the shaft beyond reach: on the way in/out rule
        lk = [f for f in held if any(lo - 1e-3 <= f['t'] <= hi + 1e-3 for lo, hi in win)
              and not any(lo - 0.02 <= f['t'] <= hi + 0.02 for lo, hi in out)]
        tr = [f for f in held if f not in lk]
        lkb = [f for f in lk if f['fails']]
        trb = [f for f in tr if {'back', 'sink'} & set(f['fails'])]
        lock_n += len(lk)
        lock_bad += len(lkb)
        tr_n += len(tr)
        tr_bad += len(trb)
        line = (f" | lock {len(lk)} failing {len(lkb)}: " +
                ' '.join(f"{f['t']:.3f}:{'/'.join(x[:5] for x in f['fails'])}" for f in lkb[:8]) +
                f" | in/out {len(tr)} back/sink {len(trb)}: " +
                ' '.join(f"{f['t']:.3f}:{'/'.join(x[:5] for x in f['fails'] if x in ('back', 'sink'))}"
                         for f in trb[:8]))
    if held or back:
        print(f"  {clip:13s} held {len(held):3d} failing {len(bad):3d} | back-of-hand frames {len(back):3d}{line}")
print(f"  audit rule: {'PASS' if not tot_bad else 'FAIL'} held frames failing {tot_bad}/{tot_held}")
if a.support:
    ok = not lock_bad and not tr_bad
    print(f"  support rule: {'PASS' if ok else 'FAIL'} lock frames failing {lock_bad}/{lock_n}, "
          f"in/out frames with back or sink {tr_bad}/{tr_n}")
