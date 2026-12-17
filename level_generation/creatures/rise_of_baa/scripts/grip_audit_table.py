#!/usr/bin/env python3
"""Grip audit table: one markdown row per audit_list.tsv entry from grip_audit/runs/<tag>.json (grip_audit_gate.py):
family, prop, hand, worst clip and frame, axis offset, depth vs back of hand, finger wrap, thumb, verdict.

Frames where the prop has left the hand (no handle samples within the palm width, or the handle axis more than 10 cm
from the palm channel: a weapon dropped in Death/Dead, a bow thrown) are counted as 'released', listed per clip, and
left out of the verdict, as are frames where the attach node is scaled to zero (the prop is not shown: the outlaw's
daggers outside attacks); every other frame is a held frame and must pass. Prints the table rows and a JSON summary
(grip_audit/table.json)."""
import json
from pathlib import Path

AUDIT = Path(__file__).resolve().parent.parent / 'grip_audit'
LONG = ('index', 'middle', 'ring', 'little')
RELEASE_CM = 10.0
DEATH_RELEASE_CM = 2.0  # the channel limit: a dying hand that opens off the channel lets go
OFFHAND = len(__import__('sys').argv) > 1 and __import__('sys').argv[1] == '--offhand'


def excess(fr, lim):
    s = max(0.0, fr['offset_cm'] - lim['max_offset']) + 2 * max(0.0, fr['depth_cm'] - lim['max_depth'])
    s += max(0.0, fr['sink_cm'] - lim['max_sink'])
    for f in LONG:
        if f in fr:
            s += max(0.0, fr[f]['gap_cm'] - lim['max_gap'])
            if f != 'little':
                s += max(0.0, lim['min_cover'] - fr[f]['wrap_deg']) / 60.0
    if 'thumb' in fr:
        s += max(0.0, min(fr['thumb']['gap_cm'], fr['thumb']['to_fingers_cm']) - lim['max_thumb_gap'])
    return s + 0.01 * len(fr['fails'])


rows, summary = [], {}
print('| # | family | prop | hand | status | worst clip @ frame (48 fps) | axis offset cm (angle) | depth vs back cm | '
      'wrap deg i/m/r/l (max gap cm) | thumb cm | held frames failing | verdict |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for k, line in enumerate(r for r in (AUDIT / 'audit_list.tsv').read_text().splitlines() if r and not r.startswith('#')):
    tag, status, family, prop, side, body, propglb, node = line.split('\t')
    if status.endswith('-offhand') != OFFHAND:
        continue
    path = AUDIT / 'runs' / f'{tag}.json'
    head = f'| {k + 1} | {family} | {prop} | {side} | {status} |'
    if not path.exists():
        print(head + ' not run | | | | | | |')
        continue
    r = json.loads(path.read_text())
    if 'error' in r:
        print(head + f" - | - | - | - | - | - | NO VERDICT: {r['error']} "
                     f"({', '.join(f'{a}={b}' for a, b in r['roots'].items())}) |")
        summary[tag] = {'verdict': 'no verdict', 'error': r['error']}
        continue
    lim = r['limits']
    held, released, hidden = [], {}, {}
    for clip, c in r['clips'].items():
        dying = any(w in clip.lower() for w in ('death', 'dead', 'die'))
        let_go = False
        for fr in c['frames']:
            if fr.get('prop_hidden'):  # zero-scale key on the attach node: the prop is not shown, nothing to grip
                hidden[clip] = hidden.get(clip, 0) + 1
                continue
            gone = fr.get('no_handle') or fr['offset_cm'] > RELEASE_CM
            # in a death clip the hand lets go: from the first frame the handle leaves the channel (2 cm) on
            let_go |= dying and (gone or fr['offset_cm'] > DEATH_RELEASE_CM)
            if gone or let_go:
                released[clip] = released.get(clip, 0) + 1
            else:
                held.append((clip, fr))
    if not held:
        print(head + ' - | prop never at the palm | - | - | - | - | NOT HELD |')
        summary[tag] = {'verdict': 'not held'}
        continue
    bad = [(c, fr) for c, fr in held if fr['fails']]
    fails = sorted({f for _, fr in bad for f in fr['fails']})
    wc, wr = max(held, key=lambda x: excess(x[1], lim))
    off = max(fr['offset_cm'] for _, fr in held)
    ang = max(fr['angle_deg'] for _, fr in held)
    dep = max(fr['depth_cm'] for _, fr in held)
    wraps = '/'.join(str(min(fr[f]['wrap_deg'] for _, fr in held)) if f in held[0][1] else '-' for f in LONG)
    gap = max(fr[f]['gap_cm'] for _, fr in held for f in LONG if f in fr)
    th = max((min(fr['thumb']['gap_cm'], fr['thumb']['to_fingers_cm']) for _, fr in held if 'thumb' in fr),
             default=None)
    sink = max(fr['sink_cm'] for _, fr in held)
    nclips = len({c for c, _ in held})
    bclips = sorted({c for c, _ in bad})
    rel = '; let go in ' + ', '.join(f'{c} ({n})' for c, n in released.items()) if released else ''
    if hidden:
        rel += f'; prop hidden (zero scale) in {sum(hidden.values())} frames of {len(hidden)} clips'
    verdict = 'PASS' if not bad else 'FAIL: ' + ', '.join(fails)
    ths = f'{th:.1f}' if th is not None else 'no thumb'
    print(head + f" {wc} {wr['t']:.3f} s @ {int(round(wr['t'] * 48))} | {off:.1f} ({ang:.0f}) | {dep:+.1f} | "
                 f"{wraps} ({gap:.1f}) | {ths} | {len(bad)}/{len(held)} in {len(bclips)}/{nclips} clips{rel} | "
                 f"{verdict} (sink {sink:.1f}) |")
    summary[tag] = {'verdict': 'pass' if not bad else 'fail', 'fails': fails, 'worst_clip': wc, 'worst_t': wr['t'],
                    'worst_row': wr, 'offset_cm': off, 'angle_deg': ang, 'depth_cm': dep, 'wraps': wraps,
                    'gap_cm': gap, 'thumb_cm': th, 'sink_cm': sink, 'failing_clips': bclips, 'released': released,
                    'hidden': hidden}
(AUDIT / ('table_offhand.json' if OFFHAND else 'table.json')).write_text(json.dumps(summary, indent=1))
