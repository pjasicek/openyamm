"""which faces of LOD0 are never in front in any frame (16 directions), by part; writes work/lod_seen.npy, which lods.py reads: pixels seen per LOD0 face"""
import sys, numpy as np; from multiprocessing import get_context
D='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus/'; sys.path[:0]=[D+'scripts/reduce',D+'scripts']; import holes as h; from glblib import Glb
f=sys.argv[1] if len(sys.argv)>1 else D+'work/lod0.glb'; V_=[(a,e) for e,o in ((8,0),(-25,22),(45,22)) for a in range(o,360+o,45)]+[(0,85),(0,-80)]
def job(a):
    c,k=a; global G
    if G is None: g=Glb(f); G=(g,h.mesh(g,'Dwarf'))
    g,(i,_,F)=G; V=g.verts(i,g.pose(g.frame(c,k/30))[0]); m=(V.min(0)+V.max(0))/2; S=np.zeros(len(F),int)
    for az,el in V_:
        w,e=np.radians(az),np.radians(el); d=np.array([np.sin(w)*np.cos(e),np.sin(e),np.cos(w)*np.cos(e)]); u=np.cross([0,1,0],d); u/=np.linalg.norm(u); v=np.cross(d,u)
        q=np.stack([(V-m)@u,(V-m)@v],1)*330+h.W/2
        _,I=h.draw(q,V@d,F); S+=np.bincount(I[I>=0],minlength=len(F))
    return S
G=None
if __name__=='__main__':
    h.W=700; g=Glb(f); J=[(c['name'],k) for c in g.d['animations'] if not c['name'].startswith('P_') for k in range(0,round(g.end(c['name'])*30)+1,2)]
    with get_context('fork').Pool(8) as p: S=sum(p.map(job,J,chunksize=4))
    np.save(D+'work/lod_seen.npy',S); print(len(J),'frames',len(S)); L=h.lab
    fam=L
    for n in np.unique(fam): m=fam==n; print(f'{n:10s} {m.sum():5d} never seen {(S[m]==0).sum():5d} seldom(<60) {((S[m]>0)&(S[m]<60)).sum():5d}')
    print('total never',(S==0).sum())
