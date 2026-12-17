#!/usr/bin/env python3
"""Time one frame of the grip audit metrics. Usage: grip_audit_profile.py <body> <prop>"""
import cProfile
import pstats
import sys
import time

import numpy as np

import grip_audit_lib as G

t0 = time.time()
rig = G.Rig(sys.argv[1], sys.argv[2])
print('rig', round(time.time() - t0, 2), 's, prop verts', len(rig.prop_pos))
cProfile.run("G.metrics(rig, 'Standing', 0.0, np.array([0.0, 0.0, -1.0]))", '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/work/grip_profile.out')
pstats.Stats('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/work/grip_profile.out').sort_stats('cumtime').print_stats(8)
