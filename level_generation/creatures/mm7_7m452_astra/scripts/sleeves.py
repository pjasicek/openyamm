"""Cross-check the centre-normal approximation with edges and the actual doublet."""
from actor import *
from collections import defaultdict
out=open(O/'checks/socket.txt','w')
for s in ('L','R'):
    n='B_'+s+'_'
    arm=ids(n+'UpperArm')|ids(n+'Forearm')|ids(n+'Hand')|ids(n+'Finger')
    outside=ids(n+'Forearm')|ids(n+'Hand')|ids(n+'Finger')
    edges=fast.edges(F[arm[F].all(1)])
    for c in body.clips:
        t,W=g.world(c)
        hits=defaultdict(list)
        for k in range(len(t)):
            V=vertices(W,k)
            sh=center(W,k,n+'UpperArm')
            axis=center(W,k,n+'Forearm')-sh
            distance=(V-sh)@(axis/np.linalg.norm(axis))
            for part in ('Doublet','Fleece'):
                f=F[tags==part]
                mask=arm&(distance>.09)
                e=edges[mask[edges].all(1)]
                cuts=e[fast.pierce(V,e,V,f)]
                if len(cuts):
                    q=np.unique(cuts)
                    d=fast.nearest(V[q],V,f,.06)[0]
                    for a,b in cuts[outside[cuts].any(1)]:
                        for v in (a,b):
                            print('boundary edge',s,c,part,k,a,b,'end',v,owner[v],'along mm',round(float(distance[v]*1000),2),'signed distance mm',round(float(d[np.searchsorted(q,v)]*1000),2),file=out)
                    hits[part].append((round(float(-d.min()*1000),2),k,len(cuts),round(float(distance[q].max()*1000)),int(outside[q].sum())))
        for part in ('Doublet','Fleece'):
            h=hits[part]
            print(s,c,part,len(h),'worst (mm,frame,edges,along mm,distal verts)',max(h,default=None),'total distal verts',sum(x[-1] for x in h),file=out)
out.close()
