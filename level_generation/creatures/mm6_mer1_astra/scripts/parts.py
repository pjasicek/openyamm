from pathlib import Path
import numpy as np, json
from scipy.spatial.transform import Rotation as Rot
from glblib import Glb
P=Path(__file__).resolve().parents[1]
A=P/'review/claude/stopC1'
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
raw,parts=json.loads((P/'work/mesh.json').read_text())
names=list(raw)
pos={k:np.array(p) for k,(p,b) in raw.items()}
par={k:b for k,(p,b) in raw.items()}
colors=dict(Skin='ecba91',Stubble='988370',Hair='624535',Cap='7b7671',Band='413d3e',Felt='827e79',
            White='ece6d3',Iris='5a7768',Pupil='261e19',Lash='805339',Lips='b47059',Mouth='653b34',
            Ear='be8264',Brow='bc9577',Shadow='75412c',Nail='f6d5bd',Tunic='43835a',Lining='243b32',
            Gold='b07b3b',Blue='435eaa',Belt='898583',Tin='aba69a',Purse='817353',Leather='af9065',
            Boot='754530',Sole='483428',Leg='493123',Wood='97542a')
palette={k:np.array(list(bytes.fromhex(c)))/255 for k,c in colors.items()}
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(1e-10)
def rot(a,v):return Rot.from_rotvec(np.deg2rad(a)*np.array(v)).as_matrix()
def X(a):return rot(a,[1,0,0])
def Y(a):return rot(a,[0,1,0])
def Z(a):return rot(a,[0,0,1])
def axis(a,b):
    u,v=unit(a),unit(b)
    n=np.cross(u,v)
    return rot(np.degrees(np.arctan2(np.linalg.norm(n),u@v)),unit(n))
def name(k):return k if k=='Club' or k.startswith('Skirt') else 'B_'+k
def unpack(ps):
    verts=[];faces=[];weights=[];labels=[];cols=[]
    for key,v,f,c,w in ps:
        faces.extend(np.array(f)+len(verts));verts.extend(v);weights.extend(w)
        labels.extend([key]*len(v));cols.extend(c)
    J=np.zeros((len(verts),4),int);W=np.zeros_like(J,float)
    for i,ws in enumerate(weights):
        for j,(k,val) in enumerate(ws.items()):J[i,j]=names.index(k);W[i,j]=val
    return np.array(verts),np.array(faces),np.array(cols),np.array(labels),J,W
V,F,cl,lab,J,W=unpack(parts[:-1])
lab=lab.astype('U12')
coat=np.flatnonzero(lab=='Doublet')
lab[coat[-588:-294]]='R_Sleeve'
lab[coat[-294:]]='L_Sleeve'
B,D,bc,*_=unpack(parts[-1:])
def skin(M):
    return np.einsum('vk,vkab,vb->va',W,M[J,:,:],np.c_[V,np.ones(len(V))])[:,:3]
if __name__=='__main__':
    import rast
    print(len(names),{k:len(f) for k,v,f,c,w in parts})
    for key,at,size in [('head',(0,-.04,1.576),.37),('body',(0,-.04,.87),1.85)]:
        rast.sheet([rast.portrait(V*.001,F,[palette[c] for c in cl],az=a,at=at,size=size,res=490,ss=2,persp=2 if key=='head' else 6)
                    for a in [0,-42,-90,180]],4,P/f'work/tmp/{key}.jpg')
