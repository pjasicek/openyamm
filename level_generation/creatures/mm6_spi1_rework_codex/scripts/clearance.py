"""Surface intersections for every inter-leg pair, using the skinned triangle edges at dense loop phases."""
from common import *
from surface import *
from itertools import combinations
legs=[s+str(k) for s in 'LR' for k in range(1,5)]
def pierces(a,b):
    # All three finite edges of A against the interior of B (Möller–Trumbore).
    v1=b[:,1]-b[:,0];v2=b[:,2]-b[:,0];hit=np.zeros(len(a),bool)
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    for k in range(3):
        origin=a[:,k];ray=a[:,(k+1)%3]-origin;h=np.cross(ray,v2);det=dot(v1,h);ok=abs(det)>1e-12
        inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=origin-b[:,0];u=inv*dot(s,h);q=np.cross(s,v1);v=inv*dot(ray,q);t=inv*dot(v2,q)
        hit|=ok&(u>1e-8)&(v>1e-8)&(u+v<1-1e-8)&(t>1e-8)&(t<1-1e-8)
    return hit
assert pierces(np.array([[[.2,.2,-1],[.2,.2,1],[2,2,1]]]),np.array([[[0.,0.,0.],[1,0,0],[0,1,0]]]))[0]
sides=sys.argv[1:] or ['before','after']
if all(s in ('before','after') for s in sides):
    sets=[(s,P/f'work/stage/roots/{s}/worlds/mm6/models/mm6_spi1.glb') for s in sides]
else:sets=[('trial',Path(sides[0]))]
for side,path in (sets if __name__=='__main__' else []):
    m=Model(Glb(path));surf=surfaces(m)[0]
    names=[m.glb.json['nodes'][i]['name'] for i in m.joints]
    names=np.array([names[j] for j in surf.j[np.arange(len(surf.j)),surf.w.argmax(1)]])
    faces={l:surf.tri[np.char.endswith(names[surf.tri[:,0]],'_'+l)] for l in legs}
    stats={};body_stats={}
    faces['Thorax']=surf.tri[names[surf.tri[:,0]]=='Thorax']
    for c in (('Walk2','Run2','Sprint') if side=='trial' else m.clips):
        end=m.clip_times(c)[-1];record={};torso={}
        for t in np.linspace(0,end,97):
            v=surf.skin(palette(m,c,t));tris={k:v[f] for k,f in faces.items()};bb={k:(a.min(1),a.max(1)) for k,a in tris.items()}
            for a,b in [*combinations(legs,2),*((l,'Thorax') for l in legs)]:
                lo,hi=bb[a];lo2,hi2=bb[b]
                if (hi.max(0)<lo2.min(0)).any() or (hi2.max(0)<lo.min(0)).any():continue
                ia=np.flatnonzero(((hi>=lo2.min(0))&(lo<=hi2.max(0))).all(1))
                if not len(ia):continue
                i,j=np.where(((hi[ia,None]>=lo2)&(lo[ia,None]<=hi2)).all(2));i=ia[i]
                if not len(i):continue
                ta=tris[a][i];tb=tris[b][j];hit=pierces(ta,tb)|pierces(tb,ta)
                if hit.any():
                    if b=='Thorax':
                        distal=~np.char.startswith(names[faces[a][i[hit],0]],'Femur')
                        if distal.any():torso[a]=torso.get(a,0)+1
                        continue
                    fa=np.char.startswith(names[faces[a][i[hit],0]],'Femur')
                    fb=np.char.startswith(names[faces[b][j[hit],0]],'Femur')
                    ds=~(fa|fb)
                    r=record.setdefault(a+'-'+b,dict(samples=0,distal_samples=0,femur_to_distal_samples=0,femur_to_femur_samples=0,first_s=float(t),max_face_pairs=0))
                    r['femur_to_distal_samples']+=int((fa^fb).any());r['femur_to_femur_samples']+=int((fa&fb).any())
                    r['samples']+=1;r['distal_samples']+=int(ds.any());r['max_face_pairs']=max(r['max_face_pairs'],int(hit.sum()))
        stats[c]=record;body_stats[c]=torso
    if side!='trial':save(P/f'review/{side}/limbs-and-torso.json',body_stats)
    save(P/'work/knee-trial.json' if side=='trial' else P/f'review/{side}/leg-intersections.json',stats)
