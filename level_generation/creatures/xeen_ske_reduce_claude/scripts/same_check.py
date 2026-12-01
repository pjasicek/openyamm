#!/usr/bin/env python3
"""Drop-in check of a candidate against its source: everything but the named primitives byte-identical.

    same_check.py <source.glb> <candidate.glb>

Compares nodes, skins (inverse bind matrices by value), animations (every sampler's input and output by value),
materials, textures, images (bytes), samplers, extensions, mesh names and extras, and every primitive's attributes and
indices resolved to bytes, plus its material and KHR_materials_variants mappings. Prints each primitive that differs
and anything else that differs."""
import json
import sys

import cape_lib  # noqa: F401 (sys.path)
from xeen_tiers import read
from swap_cape import raw


def blob(doc, binary, i):
    return raw(doc, binary, i).tobytes()


def image(doc, binary, im):
    v = doc['bufferViews'][im['bufferView']]
    return binary[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]


def main():
    (d0, b0), (d1, b1) = read(sys.argv[1]), read(sys.argv[2])
    bad = []
    for key in ('nodes', 'materials', 'textures', 'samplers', 'scenes', 'extensions', 'extensionsUsed'):
        if d0.get(key) != d1.get(key):
            bad.append(key)
    if [image(d0, b0, i) for i in d0.get('images', [])] != [image(d1, b1, i) for i in d1.get('images', [])]:
        bad.append('images')
    for s0, s1 in zip(d0.get('skins', []), d1.get('skins', [])):
        if s0['joints'] != s1['joints'] or blob(d0, b0, s0['inverseBindMatrices']) != blob(d1, b1, s1['inverseBindMatrices']):
            bad.append('skins')
    for a0, a1 in zip(d0.get('animations', []), d1.get('animations', [])):
        if a0['name'] != a1['name'] or a0['channels'] != a1['channels']:
            bad.append('animation ' + a0['name'])
            continue
        for s0, s1 in zip(a0['samplers'], a1['samplers']):
            if s0.get('interpolation') != s1.get('interpolation') or blob(d0, b0, s0['input']) != blob(d1, b1, s1['input']) \
                    or blob(d0, b0, s0['output']) != blob(d1, b1, s1['output']):
                bad.append('animation ' + a0['name']); break
    if len(d0['meshes']) != len(d1['meshes']):
        bad.append('mesh count')
    changed = []
    for m0, m1 in zip(d0['meshes'], d1['meshes']):
        if m0.get('name') != m1.get('name') or m0.get('extras') != m1.get('extras'):
            bad.append('mesh ' + str(m0.get('name')))
        for k, (p0, p1) in enumerate(zip(m0['primitives'], m1['primitives'])):
            same = p0.get('material') == p1.get('material') and p0.get('extensions') == p1.get('extensions') \
                and sorted(p0['attributes']) == sorted(p1['attributes']) \
                and all(blob(d0, b0, p0['attributes'][a]) == blob(d1, b1, p1['attributes'][a]) for a in p0['attributes']) \
                and blob(d0, b0, p0['indices']) == blob(d1, b1, p1['indices'])
            mat_same = p0.get('material') == p1.get('material') and p0.get('extensions') == p1.get('extensions')
            if not same:
                changed.append('%s/%d %s%s' % (m0.get('name'), k, d0['materials'][p0['material']]['name'],
                                               '' if mat_same else ' (MATERIAL OR VARIANTS CHANGED)'))
    print('changed primitives:', ', '.join(changed) or 'none')
    print('other differences:', ', '.join(sorted(set(bad))) or 'none')


if __name__ == '__main__':
    main()
