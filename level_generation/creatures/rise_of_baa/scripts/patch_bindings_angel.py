#!/usr/bin/env python3
"""One-off edit of bindings_l8.py (lane L8): the Corrupted Angel binds the MM7 angel's sword and shield but not its
crested helmet (Maestro's angel is bareheaded; the T skin paints his hair and beard, which the helmet would hide).
Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'bindings_l8.py'
t = p.read_text()
old = "                        'note': 'One Maestro set (xm1002w) for 658-660: one skin.',\n"
new = ("                        'note': 'One Maestro set (xm1002w) for 658-660: one skin. No helmet attachment (Maestro: '\n"
       "                                'bareheaded); the MM7 sword and shield stand in for his lightning whip and round shield.',\n"
       "                        'attachments': [{'model': 'worlds/mm7/models/mm7_m150_sword.glb', 'node': 'Sword'},\n"
       "                                        {'model': 'worlds/mm7/models/mm7_m150_shield.glb', 'node': 'Shield'}],\n")
assert old in t
t = t.replace(old, new, 1)
tmp = p.with_name('.bindings_l8.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
