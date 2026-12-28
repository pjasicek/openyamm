"""what the game draws: front faces with alpha. Red = the first opaque surface is a back face and no front face follows within 12 mm. cull.py [clip,frame,az,el,x,y,z,size ...]"""
import sys;P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra';sys.path.insert(0,P+'/claude')
import numpy as np,collections;from posed import *;from bvh import Tree;from PIL import Image;from pathlib import Path
P=str(P);p=Pose(0);tex={}
for k in np.unique(p.map):
    f=__import__('pathlib').Path(P+f'/claude/out/cut_{k}.png')
    if k and f.exists():a=Image.open(f);tex[str(k)]=np.asarray(a.convert('RGBA'))[...,3]
print({k:v.shape for k,v in tex.items()})
def opaque(k,x,v):
    F=p.f[k];a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]];e1,e2=b-a,c-a;q=x-a;d11=(e1*e1).sum(1);d12=(e1*e2).sum(1);d22=(e2*e2).sum(1);q1=(q*e1).sum(1);q2=(q*e2).sum(1);D=d11*d22-d12**2+1e-20;s=(d22*q1-d12*q2)/D;t=(d11*q2-d12*q1)/D
    uv=p.uv[F[:,0]]*(1-s-t)[:,None]+p.uv[F[:,1]]*s[:,None]+p.uv[F[:,2]]*t[:,None];o=np.ones(len(k),bool)
    for m,A in tex.items():
        w=p.map[k]==m;h,W=A.shape;o[w]=A[np.clip(np.floor(uv[w,1]*h).astype(int),0,h-1),np.floor(uv[w,0]*W).astype(int)%W]>127
    return o
N=520;ims=[];C=collections.Counter();tot=0
S=sys.argv[1:] or ['Standing,0,0,0,0,0,.9,1.95','Standing,0,45,10,0,0,.9,1.95','Standing,0,20,0,0,-.06,1.58,.42','Standing,0,90,0,0,.02,1.55,.5','Standing,0,60,3,.27,-.1,.95,.62','Attack,14,0,0,0,0,1.1,1.95','Death,30,160,25,0,1,.25,.8','Dead,0,45,35,0,.6,.1,1.4']
for q in S:
    c,i,*w=q.split(',');az,el,x,y,z,s=map(float,w);t,g=p.clip(c);v=g(int(i));tr=Tree(v,p.f);n=np.cross(v[p.f[:,1]]-v[p.f[:,0]],v[p.f[:,2]]-v[p.f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    a,e=np.radians([az,el]);d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);u=np.cross(d,r);X,Y=np.meshgrid(np.linspace(-.5,.5,N)*s,-np.linspace(-.5,.5,N)*s);o=np.array([x,y,z])+X.ravel()[:,None]*r+Y.ravel()[:,None]*u+4*d
    M=len(o);t0=np.zeros(M);first=np.full(M,-1);td=np.full(M,99.);vis=np.full(M,-1);tv=np.full(M,99.);live=np.arange(M)
    for _ in range(14):
        h=tr.ray(o[live]-d*t0[live][:,None],np.tile(-d,(len(live),1)),9.);k=np.asarray(h[1]);dist=np.asarray(h[0],float);ok=k>=0;live,k,dist=live[ok],k[ok],dist[ok]
        if not len(live):break
        t1=t0[live]+dist;op=opaque(k,o[live]-d*t1[:,None],v);fr=n[k]@d>0;nb=op&(first[live]<0);first[live[nb]]=k[nb];td[live[nb]]=t1[nb];nv=op&fr;vis[live[nv]]=k[nv];tv[live[nv]]=t1[nv];t0[live]=t1+2e-5;live=live[~nv]
        if not len(live):break
    col=np.full((M,3),[150,160,175.]);w=vis>=0;col[w]=(70+150*abs(n[vis[w]]@np.array([.3,-.5,.8])))[:,None];bad=(first>=0)&(tv-td>.012);col[bad]=[255,30,30];tot+=(first>=0).sum()
    for k in first[bad]:C[str(p.m[k]),str(p.map[k])]+=1
    print(q,'bad %.2f %%'%(100*bad.sum()/(first>=0).sum()),flush=True);ims.append(Image.fromarray(col.reshape(N,N,3).astype(np.uint8)))
print(C.most_common(12));W=Image.new('RGB',(4*N,-(-len(ims)//4)*N))
for k,i in enumerate(ims):W.paste(i,(k%4*N,k//4*N))
W.save(P+'/work/tmp/cull.png')
