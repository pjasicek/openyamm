"""Small picture maker without Blender or game: rays on a posed triangle soup, light as in the game (sun from the front left, sky), alpha maps, base colour, normals.
shoot(soup, az, el, centre, size, n) -> picture n x n. soup: v f n(per corner) uv(per corner) tex(per face, index in texs) texs[(rgba 0..1, normal|None, emission rgb map|None)] tint(per face)"""
import numpy as np
from scipy import ndimage
from bvh import Tree
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def tangent(v,f,uv):
    t=v[f];e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0];d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];dt=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];dt=np.where(abs(dt)<1e-14,1e-14,dt);return unit((e1*d2[:,1:]-e2*d1[:,1:])/dt[:,None]),unit((e2*d1[:,:1]-e1*d2[:,:1])/dt[:,None])
def pick(im,uv):
    h,w=im.shape[:2];c=[np.clip((1-uv[:,1])*h-.5,0,h-1),np.clip(uv[:,0]*w-.5,0,w-1)];return np.stack([ndimage.map_coordinates(im[...,i],c,order=1,mode='nearest') for i in range(im.shape[2])],-1)
def shoot(s,az,el,c,size,n=700,bg=(110,120,135),sun=(-.45,.55,.7),amb=.42,ss=2,occ=0,persp=0):
    N=n*ss;a,e=np.radians([az,el]);d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=unit(np.cross([0,0,1.],d));u=np.cross(d,r);g=((np.arange(N)+.5)/N-.5)*size;X,Y=np.meshgrid(g,-g);P0=np.asarray(c)+X.ravel()[:,None]*r+Y.ravel()[:,None]*u
    if persp:eye=np.asarray(c)+d*persp;D=unit(P0-eye);o=np.broadcast_to(eye,P0.shape).copy()
    else:D=np.broadcast_to(-d,P0.shape);o=P0+4*d
    T=Tree(s['v'],s['f']);col=np.tile(np.array(bg)/255.,(N*N,1));go=np.arange(N*N);t0=np.zeros(N*N);L=unit(sun[0]*r+sun[1]*u+sun[2]*d);tu,bv=tangent(s['v'],s['f'],s['uv'])
    for _ in range(10):
        t,j,_h=T.ray(o[go]+t0[go][:,None]*D[go],D[go],12.);h=j>=0;go,t,j=go[h],t[h],j[h]
        if not len(go):break
        t0[go]+=t;x=o[go]+t0[go][:,None]*D[go];A,B,C=(s['v'][s['f'][j,k]] for k in range(3));cr=np.cross(B-A,C-A);n2=(cr*cr).sum(1)+1e-30;w0=(np.cross(C-B,x-B)*cr).sum(1)/n2;w1=(np.cross(A-C,x-C)*cr).sum(1)/n2;w=np.clip(np.c_[w0,w1,1-w0-w1],0,1);uv=np.einsum('nk,nkj->nj',w,s['uv'][j]);nn=unit(np.einsum('nk,nkj->nj',w,s['n'][j]));rgba=np.ones((len(j),4));em=np.zeros((len(j),3))
        for q in np.unique(s['tex'][j]):
            k=s['tex'][j]==q;im,nm,ei=s['texs'][q];z=pick(im,uv[k]);rgba[k,:z.shape[1]]=z
            if nm is not None:b=pick(nm,uv[k])*2-1;nn[k]=unit(tu[j[k]]*b[:,:1]+bv[j[k]]*b[:,1:2]+nn[k]*np.maximum(b[:,2:],.1))
            if ei is not None:em[k]=pick(ei,uv[k])
        ok=(rgba[:,3]>.5)&(s['tint'][j,0]>=0);nn=np.where(((nn*D[go]).sum(1)>.35)[:,None],-nn,nn);lam=np.clip(nn@L,0,1);sky=.5+.5*nn[:,2];lin=(rgba[:,:3]*np.maximum(s['tint'][j],0))**2.2*(amb*(.55+.45*sky)+1.15*lam)[:,None]
        if occ:
            rng=np.random.default_rng(1);oc=np.zeros(len(j));fn=np.where(((T.fn[j]*D[go]).sum(1)>0)[:,None],-T.fn[j],T.fn[j])
            for _k in range(occ):q=np.broadcast_to(unit(rng.normal(size=3)),fn.shape);q=np.where(((fn*q).sum(1)>0)[:,None],q,-q);oc+=T.ray(x+fn*.002,q,.12)[1]>=0
            lin*=(1-.55*oc/occ)[:,None]
        out=np.clip(lin+em**2.2,0,1)**(1/2.2);col[go[ok]]=out[ok];go=go[~ok];t0[go]+=2e-4
    return (col.reshape(n,ss,n,ss,3).mean((1,3))*255+.5).clip(0,255).astype('u1')
def soup(parts):
    """parts: list of dicts v f n uv tex tint -> one soup; every part has its own texture triple"""
    o=dict(v=[],f=[],n=[],uv=[],tex=[],tint=[],texs=[]);k=0
    for i,p in enumerate(parts):
        o['v'].append(p['v']);o['f'].append(p['f']+k);k+=len(p['v']);o['n'].append(p['n']);o['uv'].append(p['uv']);o['tex'].append(np.full(len(p['f']),i));o['tint'].append(np.broadcast_to(p.get('tint',(1,1,1)),(len(p['f']),3)));o['texs'].append(p['tex'])
    return {a:(b if a=='texs' else np.concatenate(b)) for a,b in o.items()}
WHITE=(np.ones((4,4,4),'f4'),None,None)
