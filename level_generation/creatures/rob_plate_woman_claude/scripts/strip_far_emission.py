"""emission.py names materials by prefix, so the far-LOD copies (KnightPlate_A_LOD2/3, their own UVs) got the LOD0 eye
slit mask too: their emission is removed (the slit is a few pixels there). Usage: strip_far_emission.py <in> <out>"""
import sys

from glb import Glb

g = Glb(sys.argv[1])
for m in g.doc['materials']:
    if '_LOD' in m['name']:
        for k in ('emissiveTexture', 'emissiveFactor'):
            m.pop(k, None)
        m.get('extensions', {}).pop('KHR_materials_emissive_strength', None)
        if m.get('extensions') == {}:
            m.pop('extensions')
        m.get('extras', {}).pop('openyamm_bloom', None)
        print('no emission on', m['name'])
g.save(sys.argv[2])
