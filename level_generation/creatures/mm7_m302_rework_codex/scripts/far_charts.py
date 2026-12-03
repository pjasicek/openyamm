"""Generate contiguous UVs on welded geometric surfaces in the repo xatlas environment."""
import sys
import numpy as np
import xatlas
d=np.load(sys.argv[1]);pos,faces=d['pos'],d['faces']
xyz,inv=np.unique(pos.round(6),axis=0,return_inverse=True)
tri=np.asarray(inv[faces],dtype=np.uint32)
atlas=xatlas.Atlas();atlas.add_mesh(xyz.astype('f'),tri)
charts=xatlas.ChartOptions();charts.max_cost=32;charts.normal_deviation_weight=.6;charts.roundness_weight=.05
pack=xatlas.PackOptions();pack.resolution=int(sys.argv[3]);pack.padding=2;pack.bruteForce=True
atlas.generate(charts,pack)
vmap,index,uv=atlas[0]
assert np.array_equal(vmap[index],tri)
np.save(sys.argv[2],uv[index])
