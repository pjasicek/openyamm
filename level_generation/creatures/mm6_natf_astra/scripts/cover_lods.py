"""Cover of breast and hips on every level: cover_lods.py <glb with STOP B2's shape in the new clips> <clay export of the shape of the candidate, it has the labels> <candidate with levels>.
Every second frame of all clips, all 16 directions of cover.py (six from below), arms, cape and cuff off. For breast piece (cups, band, rim) and hip piece (belt, pelt, lining, cloths, thigh cords; the ankle cords do not count): pixels where STOP B2 shows this cloth and the level shows skin (lost), and the other way round (won). Net = lost - won; below zero means more cover than at STOP B2.
No region of skin is needed for this: on far levels one triangle of skin runs from belly to shoulder."""
import sys
sys.argv.append('--noarm')
from cover import *
from rast import _l
from glblib import Glb
from scipy.spatial import cKDTree
SK=['Skin','Back','Armour']; TOP=['Plate','Plate.Back','Rim']; HIP=['Waist','HipFur','HipFur.Under','Lining','Loin','LoinInside','Panel.L','HipCord.R']
def kind(t): return np.where(np.isin(t,SK),1,np.where(np.isin(t,TOP),2,np.where(np.isin(t,HIP),3,0)))
ALL=Stage(Path(sys.argv[2]),{}); K0=cKDTree(ALL.v[:,:3]); ARM=[f'B_{q}_{n}' for q in 'LR' for n in ('UpperArm','UpperArmTwist','Forearm','ForearmTwist','Hand')]
g=Glb(sys.argv[3]); T_=np.load(P/'work/lod/levels_index.npz'); MESH=[(s,None,None,None,s.f,kind(s.labels.astype(str)[s.f[:,0]])) for s in (A_,B_)]
for l in (1,2,3):
    V,J,W,F,G=[],[],[],[],[]; o=0
    for w,p in enumerate(g.d['meshes'][l]['primitives']):
        a=p['attributes']; v=g.acc(a['POSITION']).astype(float); V.append(v); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float)); F.append(g.acc(p['indices']).reshape(-1,3).astype(int)+o); G.append(T_[f'LOD{l}_{w}'].astype(str)); o+=len(v)
    V,J,W,F,G=map(np.concatenate,(V,J,W,F,G)); W=W/W.sum(1,keepdims=True); assert len(G)==len(F); on=ALL.own.astype(str)[K0.query(V)[1]]; arm=np.isin(on,ARM)|(np.char.find(on,'Finger')>=0); keep=~(np.char.startswith(G,'Cap')|np.char.startswith(G,'Cuff')|arm[F].any(1)); MESH.append((None,V,J,W,F[keep],kind(G[keep])))
for _,_,_,_,_,k in MESH: assert min((k==i).sum() for i in (1,2,3))>5
def look(v,F,kd,m,a,e):
    S=R/1.5; nn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); a,e=np.radians([a,e]); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); u=np.cross(d,r); q=v-m; p=np.ascontiguousarray(np.c_[R/2+q@r*S,R/2-q@u*S,-(q@d)],'f4'); k=np.flatnonzero(nn@d>0); f=np.ascontiguousarray(F[k],'i4'); z=np.empty(R*R,'f4'); ix=np.empty(R*R,'i4'); bc=np.zeros((R*R,3),'f4'); _l.rast(ptr(p),ptr(f),len(f),R,R,ptr(z),ptr(ix),ptr(bc)); o=np.zeros(R*R,int); h=ix>=0; o[h]=kd[k[ix[h]]]; return o
def run(c):
    A_.load(c); B_.load(c); out=[]
    for i in range(0,len(B_.t),2):
        m=B_.point('B_Spine',i); V=[np.asarray(s.pose(i),float) if s is not None else np.einsum('vk,vkab,vb->va',W,B_.M[i][J][:,:,:3],np.c_[v,np.ones(len(v))])@C.T for s,v,J,W,_,_ in MESH]; row=np.zeros((4,2,3)); one=np.full((4,2),-9e9); at_=np.zeros((4,2))
        for a,e in VW:
            I=[look(v,q[4],q[5],m,a,e) for v,q in zip(V,MESH)]
            for j in range(4):
                for r_,k in enumerate((2,3)): q=np.array([((I[0]==k)&(I[j+1]==1)).sum(),((I[0]==1)&(I[j+1]==k)).sum(),(I[0]==k).sum()]); row[j,r_]+=q; w_=100*(q[0]-q[1])/max(q[2],2000); at_[j,r_]=np.where(w_>one[j,r_],VW.index((a,e)),at_[j,r_]); one[j,r_]=max(one[j,r_],w_)
        out.append(np.concatenate([row,one[:,:,None],at_[:,:,None]],2))
    return c,np.array(out)
if __name__=='__main__':
    with get_context('fork').Pool(8) as p: res=p.map(run,CL,1)
    print('pixels of 2.1 mm, per frame, sum over 16 directions. cloth of STOP B2 | LOD0..LOD3: lost to skin / won from skin (net of the worst frame, key; net of the mean in % of the cloth)'); bad=[]
    for c,x in res:
        for j,n in ((0,'hip'),(1,'breast')):
            y=x[:,:,1-j]; t=[]
            for l in range(4):
                net=y[:,l,0]-y[:,l,1]; t.append(f'{y[:,l,0].mean():6.0f}/{y[:,l,1].mean():6.0f} ({int(net.max()):6d}, {2*int(net.argmax()):2d}; {100*net.mean()/y[:,l,2].mean():5.1f} %)')
                if net.max()>0: bad.append((c,n,f'LOD{l}',int((net>0).sum()),len(net),int(net.max()),f'{100*(net/y[:,l,2]).max():.1f} %'))
            print(f'{c:9s}{n:7s}{y[:,0,2].mean():8.0f} |',' | '.join(t))
    print('worst single picture (one frame, one direction), net in % of the cloth in it: LOD0..LOD3'); [print(f'{c:9s}{n:7s}',*[(lambda b:f'{b[3]:6.1f} (key {2*int(x[:,l,1-j,3].argmax()):2d}, {VW[int(b[4])]})')(x[x[:,l,1-j,3].argmax(),l,1-j]) for l in range(4)]) for c,x in res for j,n in ((0,'hip'),(1,'breast'))]
    print('frames with less cover than STOP B2 (clip, piece, level, frames, of, worst net pixels, in % of the cloth in that frame):'); [print('  ',*b) for b in bad] or print('   none')
