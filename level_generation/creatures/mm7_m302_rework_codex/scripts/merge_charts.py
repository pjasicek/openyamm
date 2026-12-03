"""Join tiny adjacent charts across real manifold edges, flatten disks and pack at surface-area scale."""
from collections import defaultdict
from pathlib import Path
import subprocess,sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import lsqr,spsolve
P=Path(__file__).resolve().parents[1]
C=P.parent/'claude_shared'
sys.path.insert(0,str(C))
from texture_quality import islands
def merged_uv(pos,faces,uv,size,level):
    xyz,inv=np.unique(pos.round(6),axis=0,return_inverse=True)
    t=inv[faces];g=islands(uv,xyz[t]);original=g.copy()
    edges=defaultdict(list)
    for i,tri in enumerate(t):
        for a,b in zip(tri,np.roll(tri,-1)):edges[tuple(sorted((a,b)))].append(i)
    neighbors=[set() for _ in t]
    for pair in edges.values():
        if len(pair)==2:
            a,b=pair;neighbors[a].add(b);neighbors[b].add(a)
    def disk(f):
        tt=t[f];e=np.sort(np.vstack((tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]])),axis=1)
        edge,count=np.unique(e,axis=0,return_counts=True)
        if count.max()>2 or len(np.unique(tt))-len(edge)+len(f)!=1:return None
        adj=defaultdict(list)
        for a,b in edge[count==1]:adj[a].append(b);adj[b].append(a)
        if not adj or any(len(n)!=2 for n in adj.values()):return None
        border=[next(iter(adj))]
        while True:
            n=next(k for k in adj[border[-1]] if len(border)==1 or k!=border[-2])
            if n==border[0]:break
            border.append(n)
        if len(border)==len(adj):return np.array(border)
    members={i:set(np.flatnonzero(g==i)) for i in np.unique(g)}
    for i in sorted(members,key=lambda j:len(members[j])):
        if i not in members or len(members[i])>=8:continue
        patch=members[i];near={g[k] for j in patch for k in neighbors[j]}-{i}
        for j in sorted(near,key=lambda j:(len(patch)+len(members[j])<8,len(members[j]))):
            if disk(list(patch|members[j])) is not None:
                members[j]|=members.pop(i);g[list(patch)]=j;break
    for ordinal,(i,faceset) in enumerate(members.items()):
        f=np.array(sorted(faceset));p=xyz[t[f]];v,idx=np.unique(t[f],return_inverse=True);tri=idx.reshape(-1,3)
        surf=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        if len(set(original[f]))>1:
            border=np.searchsorted(v,disk(f));bound=xyz[v[border]]
            lens=np.linalg.norm(np.roll(bound,-1,axis=0)-bound,axis=1);theta=2*np.pi*np.r_[0,np.cumsum(lens[:-1])]/lens.sum()
            # Least-squares conformal flattening, with the two farthest fixed boundary points.
            ab=p[:,1]-p[:,0];ac=p[:,2]-p[:,0];dx=np.linalg.norm(ab,axis=1)
            cx=(ab*ac).sum(1)/dx;cy=surf/dx
            q=np.stack((cx+1j*cy-dx,-cx-1j*cy,dx+0j),axis=1)/np.sqrt(np.maximum(surf[:,None],1.e-12))
            mat=sparse.coo_matrix((q.ravel(),(np.repeat(np.arange(len(f)),3),tri.ravel())),shape=(len(f),len(v))).tocsr()
            pins=border[[0,np.abs(theta-np.pi).argmin()]];free=np.setdiff1d(np.arange(len(v)),pins)
            z=np.zeros(len(v),complex);z[pins]=[0,1]
            z[free]=lsqr(mat[:,free],-mat@z,atol=1.e-9,btol=1.e-9)[0]
            flat=np.c_[z.real,z.imag]
            def signs(plane):
                a,b=(plane[tri[:,j]]-plane[tri[:,0]] for j in [1,2]);return a[:,0]*b[:,1]-a[:,1]*b[:,0]
            if signs(flat).min()<1.e-11:
                adj=sparse.coo_matrix((np.ones(tri.size),(tri.ravel(),np.roll(tri,-1,axis=1).ravel())),shape=(len(v),len(v))).tocsr()
                adj=(adj+adj.T).sign();lap=sparse.diags(np.ravel(adj.sum(1)))-adj
                flat[border]=np.c_[np.cos(theta),np.sin(theta)]
                interior=np.setdiff1d(np.arange(len(v)),border)
                if len(interior):flat[interior]=spsolve(lap[interior][:,interior],-lap[interior][:,border]@flat[border])
            uv[f]=flat[tri]
        q=uv[f];a,b=q[:,1]-q[:,0],q[:,2]-q[:,0]
        area=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()
        uv[f]=(q-q.reshape(-1,2).min(0))*np.sqrt(surf.sum()/max(area,1e-14))+[ordinal%15,ordinal//15]
    inp=P/f'work/merged{level}.npz';out=P/f'work/packed{level}.npz';np.savez(inp,uv=uv,vert=t)
    subprocess.run([C/'xatlas_venv/bin/python',C/'xatlas_charts.py','pack',inp,out,'--size',str(size),'--padding','1','--steps','2','--fine','2'],check=True)
    packed=np.load(out)['uv']
    sparrow=P/f'work/far{level}_sparrow.npz'
    source=P/f'work/far{level}_packing_input.npz'
    # Freeze the selected layout to make rebuilding the export deterministic.
    import hashlib
    digest=hashlib.sha256(packed.tobytes()).hexdigest()
    marker=sparrow.with_suffix('.sha256')
    if not (sparrow.exists() and marker.exists() and marker.read_text()==digest):
        np.savez(source,uv=packed,island=g)
        subprocess.run([C/'sparrow_venv/py/bin/python','-I',C/'sparrow_pack.py',source,sparrow,'--size',str(size),
                        '--rotation','90','--runs','4','--seconds','6','--sep','2.5','--fill','.57'],check=True)
        marker.write_text(digest)
    return np.load(sparrow)['uv']
