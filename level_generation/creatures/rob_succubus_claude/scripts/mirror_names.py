"""Swap the L and R in every 'Bip01 L ...' / 'Bip01 R ...' node name (MM9's raw Bip01 L is the body's right side), so
side-by-name tools (rise_of_baa/scripts/grip_audit_gate.py --side R, grip_audit_viewer.py) see the wand/staff hand as
the right hand. Node names only; a review copy, never a build step.
Usage: mirror_names.py <in.glb> <out.glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

g = Glb(Path(sys.argv[1])); n = 0
for node in g.json['nodes']:
    name = node.get('name', '')
    if name.startswith('Bip01 L '):
        node['name'] = 'Bip01 R ' + name[8:]; n += 1
    elif name.startswith('Bip01 R '):
        node['name'] = 'Bip01 L ' + name[8:]; n += 1
for anim in g.json.get('animations', []):
    pass   # channels target node indices, not names
g.write(Path(sys.argv[2])); print('MIRRORED', n)
