"""Titan rest_error, using exact nearest points from reduce_ladder's BVH instead of sampled clouds."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sets5 import *
from ladder5 import cuts
import photos
from swatch import titled,sheet
from contacts import hits
b=np.load(D/'sets.npz')
regions=b['region']
report={}
height=float(np.ptp(posed('Standing')[0,:,2]))/1000
colors=np.array([[69,101,132],[66,176,160],[231,194,88],[238,120,54],[222,47,51]])
def region_counts(sel):
    return {str(k):int((regions[sel]==k).sum()) for k in sorted(set(regions))}
report['source']=region_counts(np.ones(len(T),bool))
for tag in cuts:
    c=np.load(D/f'mesh_{tag}.npz')
    tri=c['src_index'][c['faces']]
    err=np.load(D/f'rest_{tag}.npy')
    assert not err[c['src_index']].any()
    hm=np.unique(np.r_[b['seams'],verts(part('Binding')&(z.mean(1)<1000))])
    peak=dict(face=float(err[verts(face)].max()),hands=float(err[verts(fist)].max()),hem=float(err[hm].max()))
    report[tag]=dict(regions=region_counts(c['sel']),head=int(head[c['sel']].sum()),rest_max=peak,
        p99=float(np.percentile(err,99)),intersections=len(hits(v,tri)))
    print(tag,report[tag],flush=True)
    if tag!='safe':continue
    assert max(peak.values())<3*height
    shade=colors[np.digitize(err[T].max(1),[.001,2,3*height,15*height])]
    mesh=dict(v=v,tri=T,n=np.load(W/'s4/bound.npz')['normals'],color=shade)
    views=[photos.background(photos.photo(mesh,yaw,676,824,(0,0,856),1810,color=True)[0]) for yaw in [0,90,180,-90]]
    titled(sheet(views,4),'Bind   /   max vertex error per source triangle in mm      •      Blue   0       Teal   0–2       Yellow   2–5.10       Orange   5.10–25.51       Red   >25.51').save(out/'rest.png')
(out/'rest.json').write_text(json.dumps(report,indent=2))
