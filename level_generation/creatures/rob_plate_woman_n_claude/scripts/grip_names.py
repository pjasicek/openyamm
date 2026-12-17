"""Names for the side-by-name grip tools (fist_solve_rob.py, grip_audit_gate.py, grip_audit_viewer.py) and back:
--to-grip swaps L and R in every 'Bip01 L/R ...' name (MM9's raw Bip01 L is her right, the sword hand; as
rob_succubus_claude/scripts/mirror_names.py) and renames EBORA's own finger joints 'Bip01 X Finger*' to
'Bip01 X OldDigit*': the graft (graft_hands.py) replaced those fingers by MPFB's Thumb/Index/Middle/Ring/Pinky chains and
left the old joints without vertices, but the tools' chain finder can still take EBORA's two-joint Finger0 for the
thumb. --back undoes both. Node names only.
Usage: grip_names.py <in glb> <out glb> --to-grip | --back"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb

src, dst, mode = sys.argv[1:4]
g = Glb(src); n = 0
for node in g.json['nodes']:
    name = node.get('name', '')
    if not (name.startswith('Bip01 L ') or name.startswith('Bip01 R ')):
        continue
    side, rest = name[6], name[8:]
    side = 'R' if side == 'L' else 'L'
    if mode == '--to-grip' and rest.startswith('Finger'):
        rest = 'OldDigit' + rest[6:]
    elif mode == '--back' and rest.startswith('OldDigit'):
        rest = 'Finger' + rest[8:]
    node['name'] = f'Bip01 {side} {rest}'; n += 1
g.write(dst); print('GRIPNAMES', n, mode)
