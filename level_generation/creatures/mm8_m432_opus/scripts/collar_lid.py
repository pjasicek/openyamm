import numpy as np, sys
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/frozen/'
q=dict(np.load(P+'geo_Body.npz')); g=dict(np.load(P+'rig.npz')); pn=[str(x) for x in g['parts']]; c=pn.index('Collar')
d=np.flatnonzero((q['part']==c)&(q['mat']=='dark')); print(len(d),'lin',q['lin'][d].sum(),'inner',q['inner'][d].sum()); U=q['uv'][d]; a=np.abs((U[:,1,0]-U[:,0,0])*(U[:,2,1]-U[:,0,1])-(U[:,1,1]-U[:,0,1])*(U[:,2,0]-U[:,0,0])); s=d[a.argmax()]; print('uv texels',(a.max()/2*2048**2).round(1),q['ri'][s],q['f'][s],q['fid'][s], g['f'][q['fid'][s]], 'uniq verts used', (q['ri']==q['f']).all())
if 'go' in sys.argv:
    assert len(q['f'])==7655
    ring=np.arange(1702,1720); lo,hi=0,0; T=[]      # zigzag over the ring, front to back: no long slivers
    l,r=1,17; prev=0
    a_=[0]; 
    L=list(ring); i,j=1,17; last=(0,)
    x,y=0,0
    i,j=0,18
    while j-i>2:
        T.append((L[i%18],L[i+1],L[(j-1)%18])); i+=1
        if j-i>2: T.append((L[i],L[j-2],L[(j-1)%18])); j-=1
    T=np.array(T); N=np.cross(g['v'][T[:,1]]-g['v'][T[:,0]],g['v'][T[:,2]]-g['v'][T[:,0]]); T[N[:,2]<0]=T[N[:,2]<0][:,[0,2,1]]; n=len(T); print(n,'triangles',T.tolist())
    e,k=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[2,0]]],1),axis=0,return_counts=True); print('open edges',(k==1).sum(),'max',k.max())
    uv=q['uv'][s]; uv=uv.mean(0)+(uv-uv.mean(0))*.5
    add=dict(f=T,uv=np.tile(uv,(n,1,1)),n=np.tile([0,0,1.],(n,3,1)),part=np.full(n,c),mat=np.full(n,'dark'),lin=np.full(n,q['lin'][s]),inner=np.full(n,q['inner'][s]),ri=T,fid=np.arange(len(g['f']),len(g['f'])+n))
    q={k:(np.concatenate([v,add[k].astype(v.dtype)]) if k in add else v) for k,v in q.items()}; g['f']=np.concatenate([g['f'],T]); g['mat']=np.concatenate([g['mat'],np.full(n,'dark').astype(g['mat'].dtype)])
    np.savez(P+'geo_Body.npz',**q); np.savez(P+'rig.npz',**g); print(q['f'].shape,g['f'].shape)
