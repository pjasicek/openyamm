"""Rename the MM9 biped joints of a GLB between 'Bip01 ...' and the B_* names of the shared attack tools
(audit_mm678_20261111/fixes/attack_tools/donor_attack.py expects a B_* target), and back. Only node names change.
Usage: rename_bones.py <in glb> <out glb> to_b|to_bip"""
import json
import struct
import sys
from pathlib import Path

PAIRS = [('Bip01 Pelvis', 'B_Pelvis'), ('Bip01 Spine', 'B_Spine'), ('Bip01 Spine1', 'B_Spine1'),
         ('Bip01 Spine2', 'B_Spine2'), ('Bip01 Neck', 'B_Neck'), ('Bip01 Head', 'B_Head')]
for s in 'LR':
    for limb in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'):
        PAIRS.append((f'Bip01 {s} {limb}', f'B_{s}_{limb}'))

src, dst, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
table = dict(PAIRS) if mode == 'to_b' else {b: a for a, b in PAIRS}
raw = src.read_bytes()
n = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + n])
rest = raw[20 + n:]
count = 0
for node in doc['nodes']:
    if node.get('name') in table:
        node['name'] = table[node['name']]
        count += 1
js = json.dumps(doc, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + len(rest)) + struct.pack('<II', len(js), 0x4E4F534A) + js + rest
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_bytes(out)
print('renamed', count, 'nodes ->', dst)
