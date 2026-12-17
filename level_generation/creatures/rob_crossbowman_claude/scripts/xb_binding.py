#!/usr/bin/env python3
"""Crossbowman (lane L6b): rewrite the L6 crossbowman block of rise_of_baa/bindings_draft.yml for the crossbow build:
attachments per tier (crossbow on Bow; helmets on B_Head; B's shield on Socket_Shield, under B_Spine2; C's plates on
the clavicles; the base bow and arrow gone), the bolt's release at the crossbow's release frame (xb_clips.py: 0.567 s),
strides from xb_stride.py (planted-foot speed x cycle, times the base's measured-to-bound ratio 0.97). Only the lines
between '# >>> L6 crossbowman' and '# <<< L6 crossbowman' change."""
import re
from pathlib import Path

F = Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'bindings_draft.yml'
IMPACT = '0.567'
WALK, RUN = '1.426', '2.905'
ATT = {
    'a': [('rob_crossbowman_crossbow', 'Bow', "the crossbow (xb_crossbow.py), its grip in the right fist"),
          ('rob_crossbowman_helm_a', 'B_Head', 'kettle hat over the white coif (xb_parts.py, L1 paint)')],
    'b': [('rob_crossbowman_crossbow', 'Bow', None),
          ('rob_crossbowman_helm_b', 'B_Head', 'round skull cap over the mail coif'),
          ('rob_crossbowman_shield_b', 'Socket_Shield', 'kite shield on the back (xb_shield.py, socket: corpse_fix.sh)')],
    'c': [('rob_crossbowman_crossbow', 'Bow', None),
          ('rob_crossbowman_helm_c', 'B_Head', 'pointed nasal helmet'),
          ('rob_crossbowman_pltop_l_c', 'B_L_Clavicle', 'flat flared pauldrons, two lames each (xb_plates.py)'),
          ('rob_crossbowman_pltop_r_c', 'B_R_Clavicle', None)],
}
SKIN_TIER = {'rob_crossbowman_a': 'a', 'rob_crossbowman_b': 'b', 'rob_crossbowman_c': 'c'}

text = F.read_text()
a = text.index('# >>> L6 crossbowman')
b = text.index('# <<< L6 crossbowman')
block = text[a:b]
block = block.replace("# Maestro shows a crossbow; the base bow and its draw clip are kept.\n",
                      "# Crossbow build 2026-12-11 (lane L6b): crossbow on Bow, clips from the humanoid set's \"2Hand Crossbow\"\n"
                      "# (retargeted, both hands gated), per-tier helmets, B's kite shield, C's plates; the bolt leaves at\n"
                      "# the release frame (0.567 s).\n")
block = re.sub(r'impact: 1\.167', f'impact: {IMPACT}', block)
block = re.sub(r'stride_length: 1\.683', f'stride_length: {WALK}', block)
block = re.sub(r'run_stride_length: 2\.031', f'run_stride_length: {RUN}', block)


def attachments(m):
    tier = SKIN_TIER[m.group(1)]
    lines = [f'  skin: {m.group(1)}', '  attachments:']
    for name, node, note in ATT[tier]:
        lines.append(f'  - model: engine/models/{name}.glb' + (f'    # {note}' if note else ''))
        lines.append(f'    node: {node}')
    return '\n'.join(lines) + '\n'


block, n = re.subn(r'  skin: (rob_crossbowman_[abc])\n  attachments:\n(?:  - model: .*\n    node: .*\n)+', attachments,
                   block)
assert n == 3, n
F.write_text(text[:a] + block + text[b:])
print('BINDING updated', n, 'tiers; impact', IMPACT, 'strides', WALK, RUN)
