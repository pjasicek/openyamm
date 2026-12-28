"""The rest pose holds the thumb inside the index finger: neither rays nor pictures reach it there. Hands are baked and painted in the pose of the stand: work/uv2/palms.npz (game and detailed vertices, metres)."""
from play import *
m=matrices('Standing')[0]; Tm=posemat(m); w=scene(m)[:len(v)]*.001; q=np.load(P/'work/uv2/Body.npz'); hi=np.load(P/'work/sculpt.npz'); names_=[k[0] if isinstance(k,(list,tuple)) else k for k in json.loads((P/'work/mesh.json').read_text())[0]]; out={}; n0=0; o=0
for k,vv,*_ in parts[:-1]:
    if k in('Face','Crop','Cap','LEye','REye'): n0+=len(vv); continue
    if k.endswith('Palm'):
        assert np.allclose(np.array(vv)/1000,q['v'][o:o+len(vv)],atol=1e-6); out[k+'_i']=np.arange(o,o+len(vv)); out[k+'_v']=w[n0:n0+len(vv)]; b=[ids.index(name(names_[i])) for i in hi[k+'_bones']]; h=hi[k+'_v'].astype(float); W_=hi[k+'_weights']; W_=W_/W_.sum(1,keepdims=True); X=np.zeros_like(h)
        for c,j in enumerate(b): X+=W_[:,c:c+1]*(h@Tm[j,:3,:3].T+Tm[j,:3,3])
        out[k+'_h']=X*.001; print(k,'detail in the pose, middle distance to the game mesh mm',np.linalg.norm(X.mean(0)-1000*out[k+'_v'].mean(0)).round(1))
    n0+=len(vv); o+=len(vv)
np.savez(P/'work/uv2/palms.npz',**out)
