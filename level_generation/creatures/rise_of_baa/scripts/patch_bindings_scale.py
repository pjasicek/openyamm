#!/usr/bin/env python3
"""One-off edit of bindings_l8.py (lane L8, batch 3): the draft scale is the base binding's scale x the Rise of Baa
height of the family's first tier / the base descriptor's MMerge MonList height (as lane L6's Soldier draft); tiers
B and on keep that scale with scale_reference to the first tier. Batch 2's heights equal their bases', so their scales
stay as written. Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'bindings_l8.py'
t = p.read_text()
t = t.replace("""Scale: the base's scale x Rise of Baa height / the base row's
MMerge MonList height, which is the base's own for every family here, so the scales are unchanged. Tiers B and C keep
`scale_reference` to tier A, as the bases do (the rats' heights differ per tier: 77 / 107 / 59).""",
"""Scale: the base's scale x the first tier's Rise of Baa height / the base
descriptor's MMerge MonList height (equal for batch 2, so its scales are the bases'; different in batch 3, e.g. the
dragons 487 against 400). Later tiers keep that scale with `scale_reference` to the first tier, as the bases do (the
rats' heights differ per tier: 77 / 107 / 59; the reference ratio comes from the sprites).""", 1)
t = t.replace("MONLIST = REPO / 'reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0/Data/Tables/MonList.txt'\n",
              "MONLIST = REPO / 'reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0/Data/Tables/MonList.txt'\n"
              "MMERGE_MONLIST = REPO / 'reference/mmerge_data_forus/Data/Tables/MonList.txt'\n", 1)
old = "def base_binding(world, descriptor):"
new = '''def mmerge_height(name):
    for line in MMERGE_MONLIST.read_text(errors='replace').splitlines()[1:]:
        f = line.split('\\t')
        if len(f) > 13 and f[13].strip() == name:
            return int(f[1])
    raise SystemExit(f'{name}: not in the MMerge MonList')


def base_binding(world, descriptor):'''
t = t.replace(old, new, 1)
old = """    base = base_binding(*spec['base'])
    out = []
    first = None
"""
new = """    base = base_binding(*spec['base'])
    out = []
    first = None
    base_h = mmerge_height(spec['base'][1])
    first_h = rows[spec['tiers'][0][1]][0]
    scale = round(base['scale'] * first_h / base_h, 4)
    scale_note = (f'scale {base["scale"]} unchanged (Rise of Baa height {first_h} = the base row\\'s)' if first_h == base_h
                  else f'scale {base["scale"]} x {first_h} / {base_h} (Rise of Baa height / the base row\\'s) = {scale}')
"""
assert old in t
t = t.replace(old, new, 1)
old = "             'scale': base['scale']}"
assert old in t
t = t.replace(old, "             'scale': scale}", 1)
old = """             f'# Base binding: {spec["base"][1]} (assets_dev/worlds/{spec["base"][0]}/models/actors.yml); scale '
             f'unchanged (Rise of Baa heights = the base rows\\').']"""
assert old in t, 'header'
t = t.replace(old, """             f'# Base binding: {spec["base"][1]} (assets_dev/worlds/{spec["base"][0]}/models/actors.yml); '
             f'{scale_note}.']""", 1)
tmp = p.with_name('.bindings_l8.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
