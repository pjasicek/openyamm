"""Parts with individual silhouette budgets. All deforming vertices retain original positions and skin weights."""
from pathlib import Path
import numpy as np
import sys
import pymeshlab as ml
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'frozen'
L=W/'lod'
# Colour 1..3 and then four shadow budgets. The backing carries quill paint at distance.
body={
 'Hair':[248,112,64,78,66,46,26],
 'Orb':[60,28,16,0,0,0,0],
 'Band':[60,26,0,0,0,0,0],
 'Plate':[142,68,34,32,28,16,0],
 'Collar':[72,36,0,12,0,0,0],
 'Cap.Down':[56,38,24,28,20,16,10],
 'Cuff.Down.R':[54,38,24,24,20,16,10],
 'HipFur.Under':[108,72,48,50,44,28,18],
 'Cap':[150,0,0,0,0,0,0],
 'Cuff.R':[112,0,0,0,0,0,0],
 'HipFur':[224,0,0,0,0,0,0],
 'Panel.L':[50,34,20,18,16,10,0],
 'Loin':[164,80,54,60,54,38,22],
 'Waist':[106,0,0,0,0,0,0],
 'HipCord.R':[108,0,0,0,0,0,0]}
blade={'Ring':[124,60,28,56,40,28,20],'Pommel':[112,50,22,44,30,18,12]}
shield={'Stitch':[156,0,0,0,0,0,0],'Rib':[160,56,24,28,18,0,0],'Grip':[60,36,18,20,16,10,0],
        'Hook':[64,36,20,16,12,0,0],'Tab':[158,0,0,0,0,0,0],'Mount':[136,136,42,38,32,24,12]}
plans={'body':(body,'Skin',[4000,1600,900,1200,1000,600,350]),
       'blade':(blade,'Ivory',[448,224,106,210,160,100,66]),
       'shield':(shield,'Leaf',[1150,574,276,360,260,150,82])}
def collapse(x,f,target,label):
    vi,fi=np.unique(f,return_inverse=True)
    v=x[vi]
    if len(f)<=target:return f
    q=np.ones(len(v))
    if label=='Skin':
        a,y,z=v.T
        q+=2.2*((z>1.45)&(y<-.076))+1.2*(abs(a)>.35)+.55*(z<.13)
    if label in ['Leaf','Ivory']:
        q+=4*((v[:,1]==v[:,1].min())|(v[:,1]==v[:,1].max()))
    s=ml.MeshSet()
    s.add_mesh(ml.Mesh(v*1000.,fi.reshape(-1,3).astype('i4'),v_scalar_array=q))
    if label!='Leaf':s.meshing_remove_duplicate_vertices()
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target),qualitythr=.18,
        preservenormal=True,preservetopology=True,optimalplacement=False,planarquadric=True,
        planarweight=.001,qualityweight=bool(np.ptp(q)),autoclean=True)
    m=s.current_mesh()
    orig={tuple(a):i for i,a in zip(vi,(v*1000).round(6))}
    result=np.array([orig[tuple(a)] for a in m.vertex_matrix().round(6)])[m.face_matrix()]
    assert len(result)>0
    return result
def pleats(f,level):
    # Corresponding inside and outside samples must follow the same drape joints.
    full=np.unique(f).reshape(2,11,9)
    rows=[8,7,5,5,5,4,3][level]
    cols=[5,3,3,3,3,3,2][level]
    a=full[0][np.ix_(np.rint(np.linspace(0,10,rows)).astype(int),np.linspace(0,8,cols).astype(int))]
    q=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],2).reshape(-1,4)
    e=np.r_[a[0,:-1],a[:-1,-1],a[-1,:0:-1],a[:0:-1,0]]
    j=np.roll(e,-1)
    pairs=np.vstack([q[:,::-1],q+99,np.c_[e,j,j+99,e+99]])
    return pairs[:,[0,1,2,0,2,3]].reshape(-1,3)
def leaf(old,level):
    # One shell through the full thickness. Two coincident hide surfaces can fold under collapse.
    nx=[5,5,3,3,3,3,3][level]
    ny=[21,15,14,20,15,10,6][level]
    t=np.linspace(-1,1,ny)[:,None]
    u=np.linspace(-1,1,nx)[None,:]
    width=.002+.193*(1-t*t)**.73*(1+.46*t)
    x=.108-.049*t+width*u
    r=np.clip((x-.113)/(-.022-.113),0,1)
    z=.089-.074*width*abs(u)-.022*r*r*(3-2*r)-.016*t*t+.0018*abs(u)*np.sin(36*t)
    v=np.stack([x,t*.735-.198+0*u,z],2).reshape(-1,3)
    a=np.arange(len(v)).reshape(ny,nx)
    f=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],2).reshape(-1,4)
    rim=np.r_[a[0,:-1],a[:-1,-1],a[-1,:0:-1],a[:0:-1,0]]
    r2=np.roll(rim,-1)
    f=np.vstack([f,f[:,::-1]+len(v),np.c_[r2,rim,rim+len(v),r2+len(v)]])
    return np.vstack([old,v,v-[0,0,.014]]),f[:,[0,1,2,0,2,3]].reshape(-1,3)+len(old)
for model,(groups,last,targets) in plans.items():
    if len(sys.argv)>1 and model not in sys.argv:continue
    gs=[dict(np.load(D/f'geo_{i}.npz')) for i in (['Body','Head'] if model=='body' else ['Gear'])]
    x=gs[0]['v']
    f=np.vstack([g['f'] for g in gs])
    labels=np.concatenate([g['lab'] for g in gs])
    labels=np.array([s.removeprefix(model+'.') if model=='body' or s.startswith(model+'.') else '-' for s in labels])
    labels[np.isin(labels,['Loin','LoinInside'])]='Loin'
    labels[np.isin(labels,['Skin','Head','Back','Armour','Lining'])]='Skin'
    labels[np.isin(np.char.partition(labels,'.')[:,0],['Eye','Iris','Pupil'])]='Orb'
    labels[np.isin(labels,['Green','Tan','Hide'])]='Leaf'
    for i,target in enumerate(targets):
        x=gs[0]["v"]
        triangles=[]
        parts=[]
        for label in [*groups,last]:
            count=groups[label][i] if label!=last else target-len(parts)
            if count<=0:continue
            local=f[labels==label]
            if label=='Leaf':x,out=leaf(x,i)
            elif label=='Loin':out=pleats(local,i)
            else:out=collapse(x,local,count,label)
            triangles.append(out)
            parts.extend([label]*len(out))
        print(model,i+1,len(parts),[(s,len(a)) for s,a in zip(dict.fromkeys(parts),triangles)],flush=True)
        assert len(parts)<=target+6
        np.savez(L/f'{model}_{i+1}.npz',v=x,f=np.vstack(triangles),lab=parts)
