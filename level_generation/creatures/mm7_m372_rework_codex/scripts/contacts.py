"""Crossings and signed distances on the actual triangles of both hands, sleeves, shoes and the dressed body."""
import sys,json
from common import *
import igl
from igl.copyleft.cgal import intersect_other
label=sys.argv[1]
src=oldpath if label=='before' else P/'export/mm7_m372.glb'
m=model(src);pr=m.primitives[0];pos=pr['positions'];tri=pr['triangles'];lab=components(pos,tri)
names=np.array([m.glb.json['nodes'][i]['name'] for i in m.joints]);nodes={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
dom=names[pr['joints'][np.arange(len(pos)),pr['weights'].argmax(1)]]
gown=lab==lab[np.argmin(abs(pos[:,1]-.65)+abs(pos[:,0]))]
sleeve=(np.char.startswith(dom,'Sleeve')|np.array([any(t in n for t in ('Forearm','UpperArm','Hand','Finger')) for n in dom]))&gown
center=pos[tri].mean(1);face=tri[:,0];tg=gown[face];ts=sleeve[tri].any(1)
def surface(f):
    verts,ind=np.unique(tri[f],return_inverse=True)
    return verts,np.ascontiguousarray(ind.reshape(-1,3),dtype=np.int64)
pairs={}
footlabels=np.unique(lab[pos[:,1]<.011]);shoes=np.isin(lab,footlabels)
hands_all=hands(pos,tri)
for side,sign in [('L',1),('R',-1)]:
    hand=hands_all&(pos[:,0]*sign>0)
    pre='B_'+side+'_' if label=='before' else 'FHP '+side+' '
    w=m.world({});wrist=w[nodes[pre+'Hand'],:3,3]
    knuckle=w[nodes[pre+('Finger2' if label=='before' else 'Middle1')],:3,3]
    axis=unit(knuckle-wrist);exposed=((pos-wrist)@axis)>0
    ownlining=ts&(center[:,0]*sign>0)
    restbody=~hand[face]&~ownlining
    # Retain the opposite arm, hands, shoes, head, cord and every facing of the torso and cloth.
    pairs[side+' hand and forearm / body']=(surface(hand[face]),surface(restbody))
    pairs[side+' palm and fingers / cuff']=(surface(hand[face]&exposed[tri].all(1)),surface(ownlining))
    lower=ownlining&(center[:,1]<wrist[1]-.045)
    pairs[side+' dropped sleeve / gown and belt']=(surface(lower),surface((tg&~ts|(abs(center[:,0])<.19)&~tg)&(center[:,1]<1.23)&~shoes[face]))
    pairs[side+' shoe / gown above hem']=(surface(shoes[face]&(center[:,0]*sign>0)),surface(tg&~ts&(center[:,1]>.165)&(center[:,1]<.83)))
for k,(a,b) in pairs.items():assert len(a[1]) and len(b[1]),k
report={}
N=int(sys.argv[2]) if len(sys.argv)>2 else 481
for clip in m.clips:
    duration=max(m.clip_times(clip));cur={};report[clip]=cur
    for phase in np.linspace(0,1,N if clip!='Dead' else 2):
        pts=m.skinned_positions(m.world(m.sample(clip,float(phase*duration))))[0][0]
        for k,((vi,fi),(vj,fj)) in pairs.items():
            a=np.ascontiguousarray(pts[vi],dtype='d');b=np.ascontiguousarray(pts[vj],dtype='d')
            r=cur.setdefault(k,dict(samples=0,crossed=0,min_gap_mm=1e5,worst_inside_mm=0,phase=None))
            r['samples']+=1
            gap=np.linalg.norm(np.maximum(0,np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0))))
            if gap*1000>r['min_gap_mm'] and gap>.0001:continue
            cross=gap<1e-8 and len(intersect_other(a,fi,b,fj,True,True)[0])>0
            d2,ix,q=igl.point_mesh_squared_distance(a,b,fj)
            norm=unit(np.cross(b[fj[ix,1]]-b[fj[ix,0]],b[fj[ix,2]]-b[fj[ix,0]]))
            signed=np.sum((a-q)*norm,axis=1)
            if cross:
                r['crossed']+=1
                val=1000*np.max(np.where(d2<.06**2,np.maximum(0,-signed),0))
                if val>=r['worst_inside_mm']:r.update(worst_inside_mm=float(val),phase=float(phase))
            gap=0 if cross else 1000*np.sqrt(min(d2.min(),igl.point_mesh_squared_distance(b,a,fi)[0].min()))
            r['min_gap_mm']=min(r['min_gap_mm'],float(gap))
    print(clip,[(k,r['crossed'],round(r['worst_inside_mm'],1)) for k,r in cur.items() if r['crossed']],flush=True)
(P/f'review/gates/{label}-surfaces.json').write_text(json.dumps(report,indent=2))

