#!/usr/bin/env python3
"""Prepare the five tier-masked exports for check_winding.py and install_model.py --engine.

Run after all family edits. Some of those edits use the shadow meshes as intermediate geometry.
The game's dedicated shadow LODs must be opaque. Tier-specific parts use zero-alpha MASK variants,
so cast from the four colour LODs, where the shadow pass honours those variants.
"""
import argparse
from pathlib import Path
import sys

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES.parents[1] / 'tools'))
from cook_model_geometry import Writer, alpha_mode, mapped_materials
from cook_models import read_glb, write_glb

FAMILIES = ('rob_corrupted_elf', 'rob_crossbowman', 'rob_dwarf', 'rob_outlaw', 'rob_troglodyte')


def has_hidden_part(document, mesh):
    return any(alpha_mode(material) == 'MASK'
               and material['pbrMetallicRoughness']['baseColorFactor'][3] == 0
               for primitive in mesh['primitives'] for material in mapped_materials(document, primitive))


def prepare(family, output):
    source = CREATURES / f'{family}_claude' / 'export' / f'{family}.glb'
    document, binary = read_glb(source.read_bytes())
    meshes = document['meshes']
    extras = meshes[0]['extras']
    # These exports put all shadow meshes last. Retain every colour mesh at its original index.
    if (len(meshes) != 8 or extras['openyamm_lods'] != [1, 2, 3]
            or extras['openyamm_shadow_lods'] != [4, 5, 6, 7]
            or any(node.get('mesh', 0) != 0 for node in document['nodes'])
            or not all(has_hidden_part(document, mesh) for mesh in meshes)):
        raise ValueError(f'{source}: expected four matching pairs of tier-masked LODs')
    del extras['openyamm_shadow_lods']
    del meshes[4:]
    binary = Writer(document, binary).compact()
    destination = output / source.name
    if destination.resolve() == source.resolve():
        raise ValueError('Keep the original family export for subsequent edits')
    destination.write_bytes(write_glb(document, binary))
    print(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Directory for the five finished GLBs')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for family in FAMILIES:
        prepare(family, args.output)
