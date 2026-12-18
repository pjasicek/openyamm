"""Preserve the front and back of the apron on the first reduction."""
from pathlib import Path
import numpy as np
import sys
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[2]/'tools'))
from build_actor_lods import generate

w = P/'work'
d = np.load(w/'bound.npz')
# Retain the actual turned hem, cuffs, apron edges and their bone weights.
pins = np.unique(d['tri'][np.isin(d['tag'], ['Skirt', 'Hem', 'Apron', 'Apron back', 'Apron edge', 'Sash edge', 'Cuff', 'Cuff edge', 'Neck', 'Band'])])
assert len(pins) > 400
# The last two meshes are staging inputs for lod_repair, which replaces them.
generate(w/'lod0.glb', w/'lods.glb', 'PeasantF2', ratios=(.50,.32,.22), max_influences=4,
         protected_points=d['v'][pins])
