"""mouth.py <level> <name=glb> ...: holes round the mouth (0.25 m square in front of the face, 1 mm a pixel, 7 directions, 5 frames of each clip); prints the count and where they lie in rest coordinates of LOD0 (part, x, height), and the parts of LOD0 there"""
import sys, numpy as np; from pathlib import Path; from collections import Counter; S_=Path(__file__).resolve().parent; sys.path[:0]=[str(S_),str(S_.parent)]; import holes as h; from glblib import Glb
h.W=260; l=sys.argv[1]
for a in sys.argv[2:]:
    n,f=a.split('='); g=Glb(f); i0,X0,F0=h.mesh(g,'Dwarf'); i,X,F=h.mesh(g,f'Dwarf_LOD{l}'); face=np.flatnonzero((X0[:,2]>.10)&(X0[:,1]>1.08)&(X0[:,1]<1.18)&(abs(X0[:,0])<.05)); hol=0; C=Counter(); pos=[]
    for c in g.d['animations']:
        for s in np.linspace(0,g.end(c['name']),5):
            S=g.pose(g.frame(c['name'],s))[0]; V0,V=g.verts(i0,S),g.verts(i,S); m=V0[face].mean(0); A=np.linalg.lstsq(np.c_[X0[face],np.ones(len(face))],V0[face],rcond=None)[0][:3].T; fw=A@[0,0,1]; fw/=np.linalg.norm(fw); up=A@[0,1,0]; up-=fw*(up@fw); up/=np.linalg.norm(up); rt=np.cross(up,fw)
            for az in (-60,-40,-20,0,20,40,60):
                w=np.radians(az); d=fw*np.cos(w)+rt*np.sin(w); u=np.cross(up,d); p=lambda V:(np.stack([(V-m)@u,(V-m)@up],1)*1000+h.W/2,V@d); q,z=p(V); D,_=h.draw(q,z,F); Db,_=h.draw(q,z,F[:,::-1]); H=(Db>-9)&(Db>D+.025); q,z=p(V0); _,I0=h.draw(q,z,F0); H&=I0>=0; hol+=int(H.sum()); k=I0[H]; C.update(h.NAMES[h.LID[k]].tolist()); pos.append(X0[F0[k]].mean(1))
    P=np.concatenate(pos); print(n,'hole pixels',hol,dict(C)); 
    if len(P): v,ct=np.unique(np.round(P,2),axis=0,return_counts=True); o=np.argsort(-ct)[:8]; print('   ',[(v[j].tolist(),int(ct[j])) for j in o])
