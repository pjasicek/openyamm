"""Identify the Dwarf's separate first reduction atlas for fix_variant_maps.py."""
import sys
from glb import Glb

g = Glb(sys.argv[1])
materials = {m['name']: m for m in g.doc['materials']}
for tier in 'ABC':
    parent = materials[f'Dwarf_{tier}_atlas0']
    child = materials[f'Dwarf_{tier}_atlas1']
    assert child['name'] != parent['name']
    child['name'] = parent['name'] + '_LOD1'
    child['extras']['openyamm_region_ramps'] = parent['extras']['openyamm_region_ramps']
g.save(sys.argv[2])
