"""Does the mane turn through itself? mane_gate.py [clips.npz ...]  -> review/claude/$STOP/mane.tsv
A depth picture of hair, back and suit (2 mm a point) from behind, 35 degrees left and 35 degrees right in the space of the chest, every key of every clip. 'inner' = visible points of hair whose face shows its back. 5 cm2 at rest; more than 14 fails (the reviewed version had 27 in Attack, the first new drape 55)."""
import sys
FILES=sys.argv[1:]; sys.argv=sys.argv[:1]
from elbow_gate import *
T_=A(tri); lab=A(labels); top=verts[T_][:,:,1].max(1)>1180; F_=T_[top&(np.linalg.norm(verts[T_][:,:,[0]],axis=2).max(1)<260)]; hair=(lab[F_]=='Mane').all(1); use,inv=np.unique(F_,return_inverse=True); F2=inv.reshape(-1,3); wu,vu=skin[use],verts[use]; STEP=2.; NW,NH=220,260
def picture(x):
    """nearest face per point; x in view space: right, up, towards the viewer; mm"""
    zb=np.full((NH,NW),-1e9); idx=np.full((NH,NW),-1); P2=x[F2]; uv=P2[:,:,:2]/STEP+[NW/2,NH/2]
    for k in range(len(F2)):
        a,b,c=uv[k]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,NW-1),min(y1,NH-1)
        if x1<x0 or y1<y0: continue
        d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); u=((gx-a[0])*(c[1]-a[1])-(gy-a[1])*(c[0]-a[0]))/d; v_=((b[0]-a[0])*(gy-a[1])-(b[1]-a[1])*(gx-a[0]))/d; ok=(u>=0)&(v_>=0)&(u+v_<=1); z=P2[k,0,2]+u*(P2[k,1,2]-P2[k,0,2])+v_*(P2[k,2,2]-P2[k,0,2]); s=zb[y0:y1+1,x0:x1+1]; w=ok&(z>s); s[w]=z[w]; idx[y0:y1+1,x0:x1+1][w]=k
    return idx
SP=names.index('B_Spine2'); C0=A([0.,1400,-90])
def views(x,R,p):
    c=(x-p)@R+rest[SP]-C0; out=[]
    for a in (0,35,-35):
        r,s=np.cos(np.radians(a)),np.sin(np.radians(a)); fwd=A([s,0,-r]); right=np.cross([0,1,0],fwd); out.append(np.stack([c@right,c[:,1],c@fwd],1))
    return out
def inner(x,R,p,seen=None):
    res=[]
    for i,q in enumerate(views(x,R,p)):
        im=picture(q); P2=q[F2]; nz=np.cross(P2[:,1]-P2[:,0],P2[:,2]-P2[:,0])[:,2]; n=np.bincount(im[im>=0],minlength=len(F2)); res.append((n,nz))
    return res
def one(a):
    b=[np.where(hair&(nz<0),n,0) for n,nz in inner(pose(a[0],a[1],wu,vu),a[0][SP],a[1][SP])]; return b[int(np.argmax([q.sum() for q in b]))]
def gate(z,clips=None,pool=None):
    out={}
    for clip in clips or dict.fromkeys(k.split('|')[0] for k in z.files):
        R,p=z[clip+'|R'],z[clip+'|p']; step=4 if clip in ('Sprint','Running') else 1; w=A(list((pool.map if pool else map)(one,[(R[i],p[i]) for i in range(0,len(R),step)]))); out[clip]=(w.sum(1)*STEP**2/100,w,step)
    return out
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('fork').Pool(8) as pool:
        for c in FILES or [str(W/'clips.npz')]:
            fail=0; lines=['Clip\tframes above 14 cm2\tlargest area cm2\tat frame']; print(c.split('/claude/')[-1],flush=True)
            for clip,(ar,w,step) in gate(np.load(c),pool=pool).items():
                k=int(ar.argmax()); fail+=ar.max()>14; lines.append(f'{clip}\t{runs(np.repeat(ar,step)>14.)}\t{ar.max():.1f}\t{k*step}')
                if ar.max()>14: print(clip,'faces',[(int(j),int(w[k][j]*STEP**2),verts[F_[j]].mean(0).round().astype(int).tolist()) for j in np.argsort(-w[k])[:4]],flush=True)
            print('\n'.join(lines).expandtabs(14)+'\nMANE GATE '+('FAILED' if fail else 'PASSED'),flush=True)
    import os; (Path(__file__).resolve().parents[1]/'review/claude'/os.environ.get('STOP','stopD')/'mane.tsv').write_text('\n'.join(lines)+'\n')
