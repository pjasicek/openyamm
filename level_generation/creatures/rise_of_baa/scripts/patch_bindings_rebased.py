#!/usr/bin/env python3
"""One-off edit of bindings_l8.py (lane L8, 2026-12-10): the rebased Serpentfly (a copy of MM9's dragonfly) and Storm
Elemental (on MM6's djinn); a spec "scale" with "scale_note" overrides the height rule (MM9's descriptor heights are
not in the MMerge MonList, and MM7's dragonfly rows are 20-50 high, which is not a body height); the base binding's
script_clips are carried (MM9 bindings have them), a spec's own script_clips added on top. Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'bindings_l8.py'
t = p.read_text()
old = """    base_h = mmerge_height(spec['base'][1])
    first_h = rows[spec['tiers'][0][1]][0]
    scale = round(base['scale'] * first_h / base_h, 4)
    scale_note = (f'scale {base["scale"]} unchanged (Rise of Baa height {first_h} = the base row\\'s)' if first_h == base_h
                  else f'scale {base["scale"]} x {first_h} / {base_h} (Rise of Baa height / the base row\\'s) = {scale}')
"""
new = """    first_h = rows[spec['tiers'][0][1]][0]
    if 'scale' in spec:
        scale, scale_note = spec['scale'], spec['scale_note']
    else:
        base_h = mmerge_height(spec['base'][1])
        scale = round(base['scale'] * first_h / base_h, 4)
        scale_note = (f'scale {base["scale"]} unchanged (Rise of Baa height {first_h} = the base row\\'s)'
                      if first_h == base_h else
                      f'scale {base["scale"]} x {first_h} / {base_h} (Rise of Baa height / the base row\\'s) = {scale}')
"""
assert old in t
t = t.replace(old, new, 1)
old = """        if spec.get('script_clips'):
            e['script_clips'] = dict(spec['script_clips'])
"""
new = """        if spec.get('script_clips') or base.get('script_clips'):
            e['script_clips'] = {**(base.get('script_clips') or {}), **(spec.get('script_clips') or {})}
"""
assert old in t
t = t.replace(old, new, 1)
old = "    'zombie': {"
new = """    'serpentfly': {'base': ('mm9', 'MM9 Dragonfly A'), 'project': 'rob_serpentfly_claude',
                   'route': 'T on a copy of mm9_dfly (user, 2026-12-10)',
                   'scale': 100.0,
                   'scale_note': 'scale 100.0 kept (MM9 Dragonfly A\\'s): Rise of Baa\\'s rows are MM7\\'s dragonfly rows, '
                                 'height 20 / 30 / 50, which is not a body height (100 x 20 / 92 would draw it a fifth '
                                 'of MM9\\'s size); check the size in game',
                   'note': 'A copy of MM9\\'s dragonfly installed as an engine model: no dependency on the MM9 world. '
                           'The binding is MM9 Dragonfly A\\'s (sockets, mouth release, script clips).',
                   'tiers': [('Serpentfly', 724, 'rob_serpentfly_a'), ('Venom Serpentfly', 725, 'rob_serpentfly_b'),
                             ('Plague Serpentfly', 726, 'rob_serpentfly_c')]},
    'storm_elemental': {'base': ('mm6', 'BGenie A'), 'project': 'rob_storm_elemental_claude',
                        'route': 'T on mm6_djn (user, 2026-12-10)',
                        'tiers': [('Whispering Elemental', 817, 'rob_storm_elemental_a'),
                                  ('Tempest Elemental', 818, 'rob_storm_elemental_b'),
                                  ('Storm Elemental', 819, 'rob_storm_elemental_c')]},
    'zombie': {"""
assert old in t
t = t.replace(old, new, 1)
tmp = p.with_name('.bindings_l8.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
