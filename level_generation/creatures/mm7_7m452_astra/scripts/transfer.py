"""Resample the same paint in model space. Transport sculpt normals through both tangent frames."""
import os
from bake import *
from scipy.spatial import cKDTree
from paint import evaluate,write_maps

def texels(part,suffix,ss):
    g=dict(np.load(W/(('bill' if part=='bill' else 'rig')+suffix+'.npz')))
    v,f=g['v'],g['f']
    d=np.load(W/f'{part}{suffix}_uv.npz')
    uv=d['uv'].astype('f4')
    uv[:,:,1]=1-uv[:,:,1]
    h=int(d['size'])
    y,x,idx,w=samples(uv,h*ss)
    faces=d['which']
    fi=faces[idx]
    t=f[fi]
    p=interp(v[t],w).astype('f4')
    n=unit(interp(fast.vnormals(v,f).astype('f4')[t],w))
    axes=tangent(n,normal_frame(v[f[faces]],uv)[idx])
    return g,h,y,x,fi,w,p,axes

def transfer(part):
    a,h,y,x,f,w,v,t=texels(part,'',1)
    near=np.load(W/f'{part}_bake.npz')['maps'][y,x]
    world=unit(np.einsum('ij,ijk->ik',near[:,:3],t))
    atlas={}
    for i,tag in enumerate(a['mats']):
        ids=np.flatnonzero(a['mat'][f]==i)
        if len(ids):
            atlas[i]=(cKDTree(np.c_[v[ids],.007*t[ids,2]]),ids)
    for l in map(int,os.getenv('FARS','321')):
        suffix=f'_LOD{l}'
        ss=2 if l==1 else 3
        g,h,y,x,fi,w,p,axes=texels(part,suffix,ss)
        values=evaluate(g,fi,w)
        maps=np.zeros((len(fi),4),'f4')
        labels=g['mat'][fi]
        for i in np.unique(labels):
            ii=np.flatnonzero(labels==i)
            tree,ids=atlas[i]
            name=g['mats'][i]
            # Keep the light edge and iron collars at the 80 px transition,
            # where the thin shells fold or disappear during decimation.
            if name=='Panels' and l==3:
                hem=ii[p[ii,2]<.827]
                values[hem,:6]=[193,183,166,0,0,0]
                values[hem,6]=232
            if name=='Haft' and l==3:
                along=p[ii,0]
                bands=ii[np.minimum(abs(along-.495),abs(along-.776))<.041]
                values[bands,:3]=[133,130,124]
                values[bands,6:8]=[122,161]
            if name=='Belt' and l>1:
                x0,y0,z0=p[ii].T*1000
                buckle=ii[(y0<-110)&(np.maximum(abs(x0),abs(z0-966))<54)&
                         ((np.maximum(abs(x0),abs(z0-966))>34)|((x0<12)&(abs(z0-966)<6)))]
                values[buckle,:3]=[204,155,68]
                values[buckle,6:8]=[112,180]
            if name.startswith('Cuff'):
                # Collapse the studs into the leather at distance.
                centre=a['v'][a['f'][a['mats'][a['mat']]=='Stud'+name[-1]]].reshape(-1,72,3).mean(1)
                dist=cKDTree(centre).query(p[ii])[0]
                dots=ii[dist<.0098]
                values[dots,:3]=[206,198,177]
                values[dots,6:8]=[121,170]
            if name=='Skin' and part=='head':
                u,b,z=p[ii].T*1000
                eye=(abs(u)-34)**2/151+(z-1595-.34*(abs(u)-34))**2/13
                values[ii[(eye<1)&(b<-117)],:3]=[170,135,76]
                values[ii[(eye<1)&(b<-117)&(abs(abs(u)-34)<3.3)],:3]=[29,16,5]
            for j in np.array_split(ii,len(ii)//150000+1):
                hit=ids[tree.query(np.c_[p[j],.007*axes[j,2]])[1]]
                vec=np.einsum('ijk,ik->ij',axes[j],world[hit])
                vec[:,2]=np.maximum(.58,vec[:,2])
                vec[:,:2]*=.84
                maps[j,:3]=unit(vec)
                maps[j,3]=near[hit,3]
        out,valid=reduce(y,x,maps,h,ss)
        assert np.isfinite(out).all() and np.min(out[:,:,2][valid])>.2
        store(part+suffix,'normal',np.round((1+unit(out[:,:,:3]))*127.5).astype('u1'),valid)
        write_maps(part+suffix,h,y,x,values,ss,out[:,:,3])
        print(part,suffix,h,len(fi),flush=True)
if __name__=='__main__':
    for part in os.getenv('SETS','head body bill').split():transfer(part)
