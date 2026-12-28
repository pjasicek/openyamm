"""Shared by the paint steps of the Claude round: the frozen UV sets as texel grids, the paint sets and their views."""
import sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
P=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(P/'scripts')); sys.path.insert(1,str(P.parent/'claude_shared'))
import rast
from nb import Tree,ss,unit
O=P/'work/repaint'; L=np.array([.2126,.7152,.0722]); Image.MAX_IMAGE_PIXELS=None
def geo(key):
    q=dict(np.load(P/f'work/uv2/{key}.npz'))
    if key=='Body':
        h=np.load(P/'work/uv2/palms.npz')      # hands in the pose of the stand (palms.py)
        for k in('R_Palm','L_Palm'): q['v'][h[k+'_i']]=h[k+'_v']
    u,i=np.unique(q['v'].round(7),axis=0,return_inverse=True) if key=='Club' else (q['v'],np.arange(len(q['v']))); i=i.ravel(); q['n']=rast.vnorm(u,i[q['f']])[i]; q['size']=int(q['size']); return q
def grid(q,N):
    """texel -> triangle and barycentrics (flat texel numbers, triangle, weights)"""
    p=np.c_[q['uv'].reshape(-1,2)*N,np.zeros(q['uv'].size//2)].astype('f4'); t=np.arange(len(p),dtype='i4').reshape(-1,3); z=np.empty(N*N,'f4'); i=np.empty(N*N,'i4'); w=np.empty((N*N,3),'f4'); r=rast.ptr
    rast._l.rast(r(p),r(t),len(t),N,N,r(z),r(i),r(w)); k=np.flatnonzero(i>=0); return k,i[k],w[k].astype(float)
def at(q,x,t,w): return np.einsum('ij,ijk->ik',w,x[q['f'][t]])
def frames(q):
    """the game's tangent frame of every triangle corner-independent part (fs_model.sc): gradients of u and v, common scale; green counts against v"""
    v,f,uv=q['v'],q['f'],q['uv']; e1,e2=v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]; d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; det=np.where(abs(det)<1e-14,1e-14,det); return e1,e2,d1,d2,det
def encode(q,t,N0,Nw):
    """world normals Nw -> tangent space of the triangles t with smooth normals N0"""
    e1,e2,d1,d2,det=(x[t] for x in frames(q)); a,b=np.cross(e2,N0),np.cross(N0,e1); T=a*d1[:,:1]+b*d2[:,:1]; B=a*d1[:,1:]+b*d2[:,1:]; s=np.sign((np.cross(e1,e2)*N0).sum(1))[:,None]; T,B=T*s,B*s
    sc=1/np.sqrt(np.maximum(np.maximum((T*T).sum(1),(B*B).sum(1)),1e-30))[:,None]; T,B=T*sc,-B*sc; g11,g22,g12=(T*T).sum(1),(B*B).sum(1),(T*B).sum(1); x,y=(Nw*T).sum(1),(Nw*B).sum(1); D=np.maximum(g11*g22-g12*g12,1e-6); return unit(np.stack([(x*g22-y*g12)/D,(y*g11-x*g12)/D,np.maximum((Nw*N0).sum(1),.02)],1))
# ---- paint sets: which parts stand in one picture. trunk and sleeves are the two halves of the tunic
def labels(q):
    lab=q['lab'].astype('U12').copy(); d=np.flatnonzero(lab=='Doublet')
    if len(d):
        z=np.load(P/'work/uv2/sleeve.npy'); s=z[q['f'][d]].min(1); lab[d]=np.where(s>0,'Sleeve_L',np.where(z[q['f'][d]].max(1)<0,'Sleeve_R','Trunk'))
    lab[q['hid']]='Hidden'; return lab
SETS=dict(face=dict(k='Head',it=[['Face','LEye','REye']],el=0,tol=.0025),hair=dict(k='Head',it=[['Crop']],el=0,tol=.003),cap=dict(k='Head',it=[['Cap']],el=28,tol=.003),
 hands=dict(k='Body',it=[['R_Palm'],['L_Palm']],el=0,tol=.0013),hands2=dict(k='Body',it=[['R_Palm'],['L_Palm']],el=0,tol=.0013,az=45),
 trunk=dict(k='Body',it=[['Trunk']],el=0,tol=.004),sleeves=dict(k='Body',it=[['Sleeve_R'],['Sleeve_L']],el=0,tol=.004),skirt=dict(k='Body',it=[['Robe']],el=0,tol=.004),
 collar=dict(k='Body',it=[['Collar'],['Binding']],el=22,tol=.003,stack=1),belt=dict(k='Body',it=[['Belt'],['Tail','Buckle']],el=0,tol=.002,stack=1),purse=dict(k='Body',it=[['Purse','Flap','Latch','Stud'],['Loop'],['Tab-1'],['Tab1']],el=0,tol=.002),
 boots=dict(k='Body',it=[['R_Boot'],['L_Boot']],el=8,tol=.003),club=dict(k='Club',it=[['Club']],el=0,tol=.003))
VIEW=dict(front=0,left=90,back=180,right=-90)
def axes(az,el): a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); r=np.array([math.cos(a),math.sin(a),0.]); return d,r,np.cross(d,r)
def layout(s,q):
    S=SETS[s]; lab=labels(q); it=[q['v'][np.unique(q['f'][np.isin(lab,i)])] for i in S['it']]; out={}; need=0; ax=1 if S.get('stack') else 0
    for v,az in VIEW.items():
        d,r,u=axes(az+S.get('az',0),S['el']); w=np.array([[np.ptp(x@r),np.ptp(x@u)] for x in it]); c=[((x@r).min()+(x@r).max())/2*r+((x@u).min()+(x@u).max())/2*u for x in it]; gap=.12*w[:,ax].mean(); tot=w[:,ax].sum()+gap*(len(it)-1); o=np.zeros((len(it),2)); p=-tot/2
        for i in range(len(it)): o[i,ax]=p+w[i,ax]/2; p+=w[i,ax]+gap
        if ax: o[:,1]*=-1
        out[v]=dict(d=d,r=r,u=u,c=np.array(c),o=o); need=max(need,tot,w[:,1-ax].max())
    return out,need*1.07
S=1254
def project(p,i,A,size,res=S): return np.stack([(.5+((p-A['c'][i])@A['r']+A['o'][i][...,0])/size)*res,(.5-((p-A['c'][i])@A['u']+A['o'][i][...,1])/size)*res],-1)
def items(s,q):
    lab=labels(q); it=np.full(len(lab),-1)
    for i,k in enumerate(SETS[s]['it']): it[np.isin(lab,k)]=i
    return it
def zbuf(s,q,A,size,res=S):
    """front faces of the set in one view: depth towards the camera (metres, -9 empty), triangle, weights"""
    it=items(s,q); f=q['f']; T=q['v'][f]; k=np.flatnonzero((it>=0)&(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@A['d']>0)); X=T[k]; xy=np.stack([project(X[:,c],it[k],A,size,res) for c in range(3)],1); p=np.concatenate([xy,-(X@A['d'])[...,None]],2).reshape(-1,3).astype('f4'); t=np.arange(len(p),dtype='i4').reshape(-1,3); z=np.empty(res*res,'f4'); i=np.empty(res*res,'i4'); w=np.empty((res*res,3),'f4'); r=rast.ptr
    rast._l.rast(r(p),r(t),len(t),res,res,r(z),r(i),r(w)); m=i>=0; return np.where(m,-z,-9.).reshape(res,res),np.where(m,k[np.maximum(i,0)],-1),w
def sample(im,uv):
    """bilinear at v-down UVs"""
    h,w=im.shape[:2]; c=[uv[:,1]*h-.5,uv[:,0]*w-.5]; return np.stack([nd.map_coordinates(im[...,k],c,order=1,mode='nearest') for k in range(im.shape[2])],-1)
def png(a,f): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f)
def load(f): return np.asarray(Image.open(f).convert('RGB'),'f4')/255
