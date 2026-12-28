"""Does the skin of the arm go through itself near the elbow? (third review, R1-3) elbow_gate.py [clips.npz]  -> review/claude/$STOP/elbow.tsv
Edges of the bare skin against its own triangles within 19 cm of the elbow, every key of every clip. 'seen' leaves out crossings inside the sleeve (more than 4 mm below its rim)."""
import sys
CLIPS=sys.argv[1] if len(sys.argv)>1 else None; sys.argv=sys.argv[:1]
from shape import *
BASE=A(rest)
def crossings(x,f,e):
    """points where an edge goes through a triangle it shares no corner with"""
    a,b,c=x[f].transpose(1,0,2); p,q=x[e].transpose(1,0,2); lo,hi=x[f].min(1),x[f].max(1); el,eh=np.minimum(p,q),np.maximum(p,q)
    i,j=np.nonzero(((el[:,None]<=hi[None])&(eh[:,None]>=lo[None])).all(2)); ok=(e[i][:,:,None]!=f[j][:,None,:]).all((1,2)); i,j=i[ok],j[ok]
    d=q[i]-p[i]; u=b[j]-a[j]; w=c[j]-a[j]; h=np.cross(d,w); det=(u*h).sum(1); det=np.where(abs(det)<1e-9,np.nan,det); s=p[i]-a[j]; m=(s*h).sum(1)/det; k=np.cross(s,u); n=(d*k).sum(1)/det; t=(w*k).sum(1)/det
    ok=(m>1e-4)&(n>1e-4)&(m+n<1-1e-4)&(t>1e-4)&(t<1-1e-4); return p[i][ok]+t[ok][:,None]*d[ok]
def bare(side):
    """skin of one arm near the elbow in the rest pose, and its edges"""
    q=verts[f].mean(1); own=(np.linalg.norm(q-joints['B_'+side+'_Forearm'],axis=1)<230)&(A(mats)=='Bone')&(q[:,0]*(1 if side=='L' else -1)>150); f1=f[own]; e=np.unique(np.sort(np.vstack([f1[:,[0,1]],f1[:,[1,2]],f1[:,[2,0]]]),1),axis=0); return f1,e
def pose(R,pos,w,q): return np.einsum('vj,vja->va',w,np.einsum('jab,vjb->vja',R,q[:,None]-BASE[None])+pos)
def sweep(R,pos,side,f1,e,weights=None,frames=None):
    use,inv=np.unique(f1,return_inverse=True); f2=inv.reshape(f1.shape); e2=np.searchsorted(use,e); w=(skin if weights is None else weights)[use]; q=verts[use]; out=[]; el,wr=names.index('B_'+side+'_Forearm'),names.index('B_'+side+'_Hand')
    for i in (range(len(R)) if frames is None else frames):
        c=crossings(pose(R[i],pos[i],w,q),f2,e2); d=np.linalg.norm(c-pos[i,el],axis=1); c=c[d<190]; ax=pos[i,wr]-pos[i,el]; L=np.linalg.norm(ax); ax=ax/L; t=(c-pos[i,el])@ax; r=np.linalg.norm(c-pos[i,el]-t[:,None]*ax,axis=1); out.append((len(c),int((~((t>.098*L+4)&(r<60))).sum())))
    return A(out)
def runs(k):
    k=np.flatnonzero(k); s=[] if len(k) else ['-']
    for a in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []: s.append(f'{a[0]}-{a[-1]}' if len(a)>1 else str(a[0]))
    return ', '.join(s)
if __name__=='__main__':
    z=np.load(CLIPS or W/'clips.npz'); lines=['Clip\tside\tframes with a crossing\tframes with one outside the sleeve\tmost in one frame']; seen=0
    for clip in dict.fromkeys(k.split('|')[0] for k in z.files):
        for side in 'RL':
            o=sweep(z[clip+'|R'],z[clip+'|p'],side,*bare(side)); seen+=(o[:,1]>0).sum(); lines.append(f'{clip}\t{side}\t{runs(o[:,0]>0)}\t{runs(o[:,1]>0)}\t{o[:,0].max()} / {o[:,1].max()}')
    OUT.mkdir(parents=True,exist_ok=True); (OUT/'elbow.tsv').write_text('\n'.join(lines)+'\n'); print('\n'.join(lines).expandtabs(12)); print('ELBOW GATE','PASSED' if not seen else f'FAILED: {seen} frames with a visible crossing')
