"""Preserve the ring rows and cloth breaks on the first reduction."""
from pathlib import Path
import numpy as np
import sys
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[2]/'tools'))
from build_actor_lods import generate

w = P/'work'
d = np.load(w/'s6/bound.npz')
# Preserve visor horns, loose hem and serpent silhouette through the first switch.
pins = np.unique(d['tri'][np.isin(d['tag'], ['Horn','Hem','Binding','Window','Tabard'])])
pins = np.union1d(pins,d['tri'][(d['tag']=='Sleeve') & (d['v'][d['tri'],2].min(1)>1.21)])
assert len(pins) > 200
# The last two meshes are staging inputs for lod_repair, which replaces them.
generate(w/'lod0.glb', w/'lods.glb', 'FighterChain', ratios=(.50,.32,.22), max_influences=4,
         protected_points=d['v'][pins])
