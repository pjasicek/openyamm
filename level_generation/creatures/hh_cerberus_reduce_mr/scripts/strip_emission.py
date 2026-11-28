#!/usr/bin/env python3
"""Drop the ember emission (emissiveTexture, emissiveFactor, pulse, bloom) from the CerbHide* materials before the far
LOD ladder, as the hound project's runtime build orders it (repair.py, then emission.py): with the emission mask on
the material, the ladder's Workbench renders show the mostly black mask instead of the base colour, and the far-LOD
colour scores then compare near-black images. build_export.sh puts the emission back with the project's own
emission.py call afterwards. Usage: strip_emission.py <in.glb> <out.glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
doc, binary = read_glb(Path(sys.argv[1])); n = 0
for m in doc['materials']:
    if m.get('name', '').startswith('CerbHide'):
        for key in ('emissiveTexture', 'emissiveFactor'):
            m.pop(key, None)
        for key in ('openyamm_pulse', 'openyamm_bloom'):
            m.get('extras', {}).pop(key, None)
        n += 1
write_glb(Path(sys.argv[2]), doc, binary)
print('EMISSION stripped from', n, 'materials')
