"""Delta gate: does each frame move away from the character's own neutral (01) as far as the template's frame moves
from the template's 01? Catches frames that pass the absolute checks only because the identity already looks that way
(heavy lids pass for "tired") or that lost the expression (a "staring" frame with ordinary eyes).

Features from the MediaPipe blendshapes in girle/measurements.json and measurements_families.json (template girla).
A feature fails when the template's change from 01 is at least MIN and ours is under RATIO of it. Only changes that
add an expression count: a feature rising, or the eyes opening (squint or eye closure falling). A falling smile or
brow only says the template's 01 is not quite neutral (girla's 01 measures as a smile).

    python3 delta_gate.py [slot ...]       prints the failures; writes girle/delta_gate.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN = 0.12
RATIO = 0.5


def features(m):
    s = m['shapes']
    avg = lambda a, b: (s[a] + s[b]) / 2
    return {
        'eyes closed': avg('eyeBlinkLeft', 'eyeBlinkRight'),
        'eyes wide': avg('eyeWideLeft', 'eyeWideRight'),
        'squint': avg('eyeSquintLeft', 'eyeSquintRight'),
        'gaze down': avg('eyeLookDownLeft', 'eyeLookDownRight') - avg('eyeLookUpLeft', 'eyeLookUpRight'),
        'jaw open': s['jawOpen'],
        'smile': avg('mouthSmileLeft', 'mouthSmileRight'),
        'frown': avg('mouthFrownLeft', 'mouthFrownRight'),
        'pucker': max(s['mouthPucker'], s['mouthFunnel']),
        'brows raised': s['browInnerUp'],
        'brows down': avg('browDownLeft', 'browDownRight'),
        'head yaw /30': m['yaw'] / 30, 'head pitch /30': m['pitch'] / 30, 'head roll /30': m['roll'] / 30,
    }


def main():
    ours = json.loads((HERE / 'girle/measurements.json').read_text())
    template = json.loads((HERE / 'measurements_families.json').read_text())['girla']
    meanings = json.loads((HERE / 'girle/mapping.json').read_text())
    meanings = meanings.get('slots', meanings)
    slots = sys.argv[1:] or sorted(ours)
    base_o, base_t = features(ours['01']), features(template['01'])
    report = {}
    for slot in slots:
        if slot == '01' or slot not in template or not template[slot] or not ours.get(slot):
            continue
        fo, ft = features(ours[slot]), features(template[slot])
        fails = []
        for name in fo:
            dt, do = ft[name] - base_t[name], fo[name] - base_o[name]
            counts = dt > 0 or name in ('squint', 'eyes closed')
            if counts and abs(dt) >= MIN and do * dt / abs(dt) < RATIO * abs(dt):
                fails.append({'feature': name, 'template_change': round(dt, 3), 'our_change': round(do, 3)})
        report[slot] = {'meaning': meanings[str(int(slot))]['meaning'], 'fails': fails}
        if fails:
            print(slot, meanings[str(int(slot))]['meaning'][:60])
            for f in fails:
                print(f"    {f['feature']:14s} template {f['template_change']:+.2f}  ours {f['our_change']:+.2f}")
    (HERE / 'girle/delta_gate.json').write_text(json.dumps(report, indent=1) + '\n')
    print(sum(bool(r['fails']) for r in report.values()), 'of', len(report), 'slots fail')


if __name__ == '__main__':
    main()
