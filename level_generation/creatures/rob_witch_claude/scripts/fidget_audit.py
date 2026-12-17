"""Compare Witch v10 contact gates to the frozen, approved v9 in work/fidget/pre."""
import collections
import json
from pathlib import Path

project = Path(__file__).resolve().parents[1]
folder = project / 'work/fidget'


def load(path):
    return json.loads(path.read_text())


def keyed(path):
    rows = load(path)['gates']
    keys = ('asset', 'clip', 'lod', 'gate', 'region')
    out = collections.defaultdict(list)
    for row in rows:
        out[tuple(row.get(k) for k in keys)].append(row)
    return out


before = keyed(folder / 'pre/gates.json')
after = keyed(folder / 'shared/gates.json')
assert before.keys() == after.keys()
improved = []
worse = []
unrelated = []
contact = {}
for k, rows in before.items():
    assert len(rows) == len(after[k])
    for old, new in zip(rows, after[k]):
        if k[1] == 'Fidget' and k[3] == 'prop_body_penetration_mm':
            contact[k[2]] = (old['worst'], new['worst'])
        if old['status'] != new['status']:
            (improved if new['status'] == 'PASS' else worse).append((k, old['status'], new['status']))
        if old.get('worst') == new.get('worst'):
            continue
        if k[1] != 'Fidget':
            unrelated.append((k, old.get('worst'), new.get('worst')))
        if new['status'] == old['status'] == 'FAIL':
            direction = 1 if old.get('comparison') == '<=' else -1
            if (new['worst'] - old['worst']) * direction > 1e-4:
                worse.append((k, old['worst'], new['worst']))
print('Fidget wand penetration (mm), original to corrected')
for key, depths in contact.items():
    print(key, *depths)
print('improved', len(improved), 'regressions', len(worse), worse[:8])
print('unrelated differences', len(unrelated), unrelated[:6])
assert not worse and not unrelated
assert len(contact) == 8 and all(new <= 2 for old, new in contact.values())

old = load(folder / 'pre/grip.json')
new = load(folder / 'grip.json')
for data in [old, new]:
    del data['body']
assert old == new
print('Grip unchanged in every frame')
assert load(folder / 'arm_hand_v10.json') == load(project / 'review/gates/arm_hand_v9.json')
print('Arm and finger gate unchanged')
assert load(folder / 'floor_gait.json') == load(project / 'review/gates/floor_gait_v9.json')
print('Floor and gait unchanged')
baseline = load(folder / 'pre/motion.json')
changed = load(folder / 'motion/rob_witch.json')
for data in [baseline, changed]:
    del data['glb']
    # Displacing the arm during Fidget changes the relative scale of body and hand motion.
    for metric in ('amp_p90', 'body_share'):
        del data['clips']['Fidget'][metric]
assert baseline == changed
print('No additional motion or deformation differences')
