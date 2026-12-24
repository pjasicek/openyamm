"""The modelled pose with back faces marked: rest_cull.py out.png"""
import sys, rt
from geo import *
r = rt.Rig('work/rig.npz'); col = r.g['col'][r.g['part']]; F = r.g['f']; sheet([view(r.V, F, col * .6 + .25, a, e, (0, 0, z), s, 900, wh=.8, cull=True, light=(.55, .75, .45)) for a, e, z, s in ((180, 0, 1.25, 1.0), (130, 10, 1.25, 1.0), (-40, 25, 1.25, 1.), (0, -20, .85, .6), (0, 0, 1.2, 1.))], 5, sys.argv[1])
