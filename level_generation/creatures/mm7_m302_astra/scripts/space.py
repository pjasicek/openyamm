"""Visible stand gap in an orthographic side view, along the forward axis, in mm."""
import numpy as np
from glblib import Glb
from bvh import P,Tree
g=Glb(P/'ready/mm7_m302.glb')
xyz=g.verts(0,g.pose(g.frame('Standing',0))[0])
a=np.load(P/'work/shape.npz')
tags=a['tags'][np.load(P/'work/indices.npy')]
assert len(tags)==len(xyz)
tri=[]
offset=0
for prim in g.d['meshes'][0]['primitives']:
    tri.append(g.acc(prim['indices']).reshape(-1,3)+offset)
    offset+=len(g.acc(prim['attributes']['POSITION']))
f=np.vstack(tri)
def tree(names):
    return Tree(xyz,f[np.isin(tags[f[:,0]],names.split())])
coat=tree('vest edge')
hair=tree('beard burn')
x,y=np.meshgrid(np.arange(-110,111),np.arange(700,981,10))
orig=np.c_[x.ravel(),y.ravel(),np.zeros(x.size)]*.001
back=hair.ray(orig,[0,0,1])[0].reshape(x.shape)
front=.5-coat.ray(orig+[0,0,.5],[0,0,-1])[0].reshape(x.shape)
gap=1000*(np.nanmin(back,axis=1)-np.nanmax(front,axis=1))
assert np.isfinite(gap).all()
print('y mm, projected open space mm (negative means overlap in profile)')
for h,space in zip(y[:,0],gap):print(h,round(float(space),2))
