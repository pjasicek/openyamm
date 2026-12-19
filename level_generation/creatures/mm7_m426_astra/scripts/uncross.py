"""Separate sides of three cuts that folded back on themselves in the default unwrap."""
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
assert not (w/'uv.blend').exists()
for part,size,moves in [
    ('head',1024,[(5167,0,752,780),(5167,1,769,755),(5168,2,737,817),
                  (5166,2,746,766),(5188,2,735,784)]),
    ('body',2048,[(1690,1,230,1857),(1693,2,223,1853),(1695,2,221,1860),
                  (4161,0,75,1310),(4161,2,78,1304),(4208,0,80,1313),
                  (4208,1,82,1298),(4208,2,87,1298),(4160,2,73,1300)])]:
    f=w/f'{part}_uv.npz'
    a=dict(np.load(f))
    u=a.setdefault('before_cuts',a['uv'])*size
    for i,j,x,y in moves:
        u[(u==u[i,j]).all(2)]=x,y
    assert np.linalg.det(u[:,1:]-u[:,:1]).min()>0
    a['uv']=u/size
    np.savez(f,**a)
