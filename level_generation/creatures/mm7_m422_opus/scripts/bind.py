#!/usr/bin/env python3
"""bind.py <actors.yml in> <out>: this model's three rows with the values of export/actors_proposal.yml. Text edit, everything else byte for byte."""
import re, sys
s = open(sys.argv[1]).read(); n = 0
def row(m):
    global n; t = m[0]
    if 'mm7_m422.glb' not in t: return t
    n += 1
    for a, b in ((r'(?<=\n    stride_length: )[\d.]+', '1.395'), (r'(?<=run_stride_length: )[\d.]+', '2.205'), (r'(?<=sprint_stride_length: )[\d.]+', '2.748'), (r'(?<=impact: )[\d.]+', '0.72')): t = re.sub(a, b, t)
    return t
s = re.sub(r'- descriptor:.*?(?=\n- descriptor:|\n# |\Z)', row, s, flags=re.S); assert n == 3, n; i, j = s.index('# MM7 Vampire (m422, descriptors 415'), s.index('- descriptor: Vampire A\n'); assert 0 < j - i < 1500
s = s[:i] + '''# MM7 Vampire (m422, descriptors 415 Vampire A / 416 Vampire B / 417 Vampire C; sprite palettes 99 / 104 / 105).
# Hand-modelled rebuild of 2026-12-24 (mm7_m422_opus). Scale: posed Standing height 1.685 m = 119.3 = native standing
# silhouette 201 px, the same for all tiers. Strides measured on the clips: walk 1.395, jog 2.205, sprint 2.748 m.
# Attack: the right claw rises over the head, the front leg steps out and the claw rakes down in a long lunge; blow at
# 0.72 s of 1.60 s. Look: the high collar meets the chin beyond 35 degrees, so keep max_yaw_degrees.
# No spells and no missile (monster_data 415-417): no cast mapping; attack_ranged only reuses the melee clip.
''' + s[j:]
open(sys.argv[2], 'w').write(s)
