"""Helper joint B_ChestPlate.R (child of B_Spine1): presses the outer corner of the right half of the breast piece, with lining and skin below it, inward while the sword arm crosses it in the Attack. The arm, the blade and the hit are not touched.
chest_joint.py: adds the joint to work/rig.npz, work/rig_full.npz, work/frozen/rig.npz and work/clips.npz. After motion.py, before export_clay.py. Always straight after last_shape.py, which writes the rig without the joint.
Weight at most .49 with the push doubled: B_Spine1 stays the first joint of every point, as the checks of cover expect."""
import os,json
from geo import *
NAME='B_ChestPlate.R'; K=(177.1/107.88625268173915)/float(np.load(P/'work/height.npy')); CE,RA=np.array([-.160,-.070,1.205])/K,np.array([.075,.095,.080])/K; TOP=.49
PUSH=json.loads((P/'scripts/chest_joint.json').read_text()) if (P/'scripts/chest_joint.json').exists() else {}
def rig(path):
    g=dict(np.load(path,allow_pickle=True)); names=[str(x) for x in g['names']]
    assert names[-1]!=NAME,'the joint is already in the rig: run last_shape.py first (a second pass takes weak weights off 30 points)'
    w=g['w'].astype(float); sp=names.index('B_Spine1'); arm=[i for i,n in enumerate(names) if n.startswith(('B_R_Upper','B_R_Fore','B_R_Hand','B_R_Finger'))]; part=g['parts'].astype(str)[g['part']]
    t=np.clip((1-np.linalg.norm((g['v']-CE)/RA,axis=1))/.6,0,1); h=np.where(np.isin(part,['Plate','Rim','Plate.Back','Lining','Skin','Armour','Back']),t*t*(3-2*t)*(1-w[:,arm].sum(1)),0)*TOP
    a=np.minimum(h,w[:,sp]*.5/1.0)
    from scipy.spatial import cKDTree
    sk=np.flatnonzero(np.isin(part,['Skin','Back'])); bk=np.flatnonzero(part=='Plate.Back'); d_,n_=cKDTree(g['v'][sk]).query(g['v'][bk],k=4); a[bk]=np.minimum(a[bk],a[sk[n_]].min(1)); a[a<.004]=0      # the band goes no further in than the skin under it
    #                                   # taken from B_Spine1 alone: in the stand nothing moves
    top=np.sort(w,1)[:,-4]>0; four=(a>0)&top                                       # four joints already: the weakest gives way to B_Spine1
    for i in np.flatnonzero(four): o=np.argsort(w[i])[-4:]; q=o[0] if o[0]!=sp else o[1]; w[i,sp]+=w[i,q]; w[i,q]=0
    w[:,sp]-=a; g['w']=np.c_[w,a].astype(g['w'].dtype); g['names']=np.array(names+[NAME]); g['parent']=np.r_[g['parent'],sp]; g['pos']=np.vstack([g['pos'],CE]); g['R']=np.concatenate([g['R'],g['R'][sp][None]]); g['donor']=np.r_[g['donor'],g['donor'][sp:sp+1]]
    tmp=Path(str(path)[:-4]+'.new.npz'); np.savez(tmp,**g); os.replace(tmp,path); print(path.name,'points on the joint',int((a>0).sum()),'least of the wanted share',round(float((a/np.maximum(h,1e-9))[h>.1].min()),2)); return g,sp

for f in ('work/rig.npz','work/rig_full.npz','work/frozen/rig.npz'): g,sp=rig(P/f)
c=dict(np.load(P/'work/clips.npz')); J=len(g['names'])
for clip in [k[:-2] for k in c if k.endswith('|R')]:
    R,p=c[clip+'|R'][:,:J-1],c[clip+'|p'][:,:J-1]; T=R[:,sp]@g['R'][sp].T; q=p[:,sp]+np.einsum('nab,b->na',T,CE-g['pos'][sp])
    if clip=='Attack':
        d=np.zeros((len(R),3))
        for k,x in PUSH.items(): d[int(k)]=np.array(x)/K/TOP
        q=q+np.einsum('nab,nb->na',T,d)
    c[clip+'|R']=np.concatenate([R,R[:,sp][:,None]],1); c[clip+'|p']=np.concatenate([p,q[:,None]],1)
tmp=P/'work/clips.new.npz'; np.savez(tmp,**c); os.replace(tmp,P/'work/clips.npz'); print('clips with',J,'joints')
