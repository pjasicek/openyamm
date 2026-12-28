"""Playback and contact checks use the files from export, attachments in socket space."""
from geo import *
from checks.motion_trace.fk import G
from PIL import Image,ImageDraw
from scipy.spatial.transform import Rotation, Slerp
from functools import lru_cache
from collections import defaultdict
import os
A=P/'review'/os.getenv("NATF_REPORT","stop_a")
Production=P/os.getenv("NATF_DIR","export")
W=P/'work/film'
Live=P.parents[2]/'assets_source/worlds/mm6/models'
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
def sample(g,t):
    # Interpolate GLB local transforms, including the two sub-frame event times.
    times,B=g.t,g.B
    i=min(max(np.searchsorted(times,t)-1,0),len(times)-2)
    u=np.clip((t-times[i])/(times[i+1]-times[i]),0,1)
    memo={}
    def calc(n):
        if n in memo:return memo[n]
        a=B[n][i:i+2]
        p=g.g.par.get(g.g.name[n])
        if p is not None:
            parent=g.g.n[p]['name']
            a=np.linalg.inv(B[parent][i:i+2])@a
        m=np.eye(4)
        m[:3,:3]=Slerp([0,1],Rotation.from_matrix(a[:,:3,:3]))(u).as_matrix()
        m[:3,3]=a[0,:3,3]*(1-u)+a[1,:3,3]*u
        memo[n]=m if p is None else calc(parent)@m
        return memo[n]
    return calc
def geom(g,sk=False):
    first=next(n for n in g.n if 'mesh' in n and (not sk or 'skin' in n))
    V=[];F=[];cols=[];parts=[];J=[];wt=[];start=0
    for p in g.j['meshes'][first['mesh']]['primitives']:
        a=p['attributes']
        v=g.acc(a['POSITION']).astype(float)
        f=g.acc(p['indices']).reshape(-1,3).astype(int)
        mat=g.j['materials'][p.get('material',0)]
        color=mat.get('pbrMetallicRoughness',{}).get('baseColorFactor',[.5]*3)
        cols.extend([np.array(color[:3])**(1/2.2)]*len(f))
        parts.extend([mat.get('name','')]*len(v))
        F.append(f+start);V.append(v);start+=len(v)
        if sk:
            w=g.acc(a['WEIGHTS_0']).astype(float)
            J.append(g.acc(a['JOINTS_0']).astype(int));wt.append(w/w.sum(1,keepdims=True))
    if Production.name=='ready' and g.j['asset']['generator']=='OpenYAMM mm6_natf_astra':
        # The renderer combines the clay materials. Recover logical surfaces by triangle order.
        name=g.j['meshes'][0]['name']
        key='body' if sk else 'blade' if 'blade' in name else 'shield'
        info=np.load(P/f'work/lod/{key}_index.npz')
        tags=np.concatenate([info[n+'_lab'] for n in (['Body','Head'] if sk else ['Gear'])])
        tags[tags=='Head']='Skin'
        tags=np.array([s.removeprefix(key+'.') for s in tags])
        if not sk:
            corners=np.vstack(F).ravel()
            return np.vstack(V)[corners],np.arange(len(corners)).reshape(-1,3),np.array(cols),np.repeat(tags,3),J,wt
        ids=np.unique(tags,return_inverse=True)[1]
        pairs,inv=np.unique(np.c_[np.vstack(F).ravel(),np.repeat(ids,3)],axis=0,return_inverse=True)
        a=pairs[:,0]
        if sk:J,wt=[np.vstack(J)[a]],[np.vstack(wt)[a]]
        return np.vstack(V)[a],inv.reshape(-1,3),np.array(cols),np.unique(tags)[pairs[:,1]],J,wt
    return np.vstack(V),np.vstack(F),np.array(cols),np.array(parts),J,wt
class Stage:
    def __init__(s,file=Production/'mm6_natf.glb',props=None):
        s.g=g=G('',file)
        sk=g.j['skins'][0]
        s.names=[g.n[i]['name'] for i in sk['joints']]
        s.ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        v,s.f,s.c,s.labels,j,w=geom(g,True)
        s.v=np.c_[v,np.ones(len(v))];s.j=np.vstack(j);s.w=np.vstack(w)
        s.own=np.array(s.names)[s.j[np.arange(len(v)),s.w.argmax(1)]]
        s.props={k:geom(G('',path))[:4] for k,path in (props if props is not None else {n:Production/f'mm6_natf_{k}_astra.glb' for n,k in [('LeafShield','shield'),('ForearmBlade','blade')]}).items()}
        s.clips=[a['name'] for a in g.j['animations']]
    def load(s,clip):
        s.t,s.B=s.g.world(clip)
        s.clip=clip
        s.M=np.stack([s.B[n] for n in s.names],1)@s.ib[None]
        return s
    def point(s,n,i):return C@s.B[n][i,:3,3]
    def pose(s,i,bones=None):
        M=s.M[i] if bones is None else bones
        return np.einsum('vjab,vj,vb->va',M[s.j,:,:],s.w,s.v)[:,:3]@C.T
    def normals(s,i):
        # The normals the game shades with, posed.
        if not hasattr(s,'n0'):
            first=next(n for n in s.g.n if 'mesh' in n and 'skin' in n)
            s.n0=np.vstack([s.g.acc(p['attributes']['NORMAL']).astype(float) for p in s.g.j['meshes'][first['mesh']]['primitives']])
        n=np.einsum('vjab,vj,vb->va',s.M[i][s.j][:,:,:3,:3],s.w,s.n0)@C.T
        return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
    def shade(s,i,keep=None):
        # Normals for scene(): the exported ones on her, plain ones on the props.
        V,F,_=s.scene(i,keep=keep)
        n=vnorm(V,F);b=s.normals(i);n[:len(b)]=b
        return n
    def prop(s,k,i):
        m=s.B[k][i]
        return (s.props[k][0]@m[:3,:3].T+m[:3,3])@C.T
    def scene(s,i,body=None,keep=None,mono=False):
        V=s.pose(i) if body is None else body
        F=s.f;cols=s.c
        for k,(_,f,c,_) in s.props.items():
            if keep is not None and k not in keep:continue
            F=np.vstack((F,f+len(V)));V=np.vstack((V,s.prop(k,i)));cols=np.vstack((cols,c))
        if mono:cols=(.728,.689,.644)
        return V,F,cols
    def pic(s,i,a=0,el=0,at=(0,0,.865),size=1.86,res=304,wh=.875,ss=1,body=None,keep=None,mono=False,**kw):
        return view(*s.scene(i,body,keep,mono),az=a,el=el,at=at,size=size,res=res,wh=wh,ss=ss,**kw)
def photo(pic):return Image.fromarray((np.clip(pic,0,1)*255).astype('u1'))
def board(cells,cols,path,labels=None):
    if not isinstance(cells[0],Image.Image):cells=list(map(photo,cells))
    w,h=cells[0].size
    if labels:h+=15
    pic=Image.new('RGB',(w*cols,h*((len(cells)+cols-1)//cols)),(31,35,40))
    for j,c in enumerate(cells):
        x=j%cols*w;y=j//cols*h
        pic.paste(c,(x,y))
        if labels:ImageDraw.Draw(pic).text((x+4,y+h-14),labels[j],fill=(250,215,154))
    pic.save(path)
def pick(s,n=10):
    return np.round(np.linspace(0,len(s.t)-1,n)).astype(int)
if __name__=='__main__':
    s=Stage()
    s.load('Standing')
    board([s.pic(0,a,res=580,wh=.687,ss=2) for a in [0,-65,90,170]],4,W/'stand.png')
    for k in ['Attack','Death','Cast','Walk2','Sprint','Hit']:
        s.load(k)
        a=[0,-74]
        if k=='Death':a=[-25,75]
        ids=pick(s,10)
        if k=='Attack':ids=[0,5,9,12,14,15,16,17,19,23]
        board([s.pic(i,j,res=216,size=2.44 if k in ('Attack','Death') else 2.08,wh=.78,at=(0,0 if j==0 else .44 if k=='Death' else -.27,.96)) for j in a for i in ids],10,W/(k+'.png'))
