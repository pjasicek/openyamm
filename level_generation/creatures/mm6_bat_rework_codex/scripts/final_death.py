"""Carry the vetted Death tracks into the selected textured and reduced source."""
from common import *
from glb import Glb as Raw
import numpy as np
from pathlib import Path
dst=Raw(P/'review/death_revision/previous-pilot.glb');src=Raw(P/'work/rig.glb')
for a,b in zip(dst.doc['animations'],src.doc['animations']):
    assert a['name']==b['name']
    for x,y in zip(a['channels'],b['channels'],strict=True):
        assert x['target']==y['target']
        s=a['samplers'][x['sampler']];t=b['samplers'][y['sampler']]
        assert np.array_equal(dst.accessor(s['input']),src.accessor(t['input']))
        old=dst.accessor(s['output']);new=src.accessor(t['output'])
        if np.array_equal(old,new):continue
        assert a['name']=='Death'
        dst.set_accessor(s['output'],new)
tmp=OUT.with_suffix('.next');dst.save(tmp);tmp.replace(OUT)
