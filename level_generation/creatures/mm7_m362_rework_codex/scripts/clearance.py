"""Test actual hand and leg surfaces against the belt weapon and garments. CGAL detects edge crossings."""
from common import *
import igl
from igl.copyleft.cgal import intersect_other
import json
m=Model(Glb(OUT));pr=m.primitives[0];lab=shells(pr);tri=pr['triangles']
pairs={'left hand / weapon':([41],[31,32,34,36,38,39]),'sheath / legs':([39],[3,5,6,30,33]),
       'left hand / clothes':([41],[3,4,5,6,7,8,9,30,33,35]),'right hand / clothes':([0],[3,4,5,6,7,8,9,30,33,35])}
for handed,hand,cuff,sleeve in [('left',41,40,37),('right',0,1,2)]:
    pairs[handed+' cuff and lower sleeve / torso']=(('lower sleeve',[cuff,sleeve]),[5,7,8,9,10])
    pairs[handed+' palm and fingers / own cuff']=(('palm',[hand]),[cuff,sleeve])
def geom(labels):
    loc,labels=labels if isinstance(labels,tuple) else (None,labels)
    t=tri[np.isin(lab[tri[:,0]],labels)]
    if loc:
        # The hand shell deliberately extends inside its turned cuff; check the exposed palm and phalanges.
        t=t[pr['positions'][t,1].max(1)<(.90 if loc=='palm' else 1.17)]
    vs,f=np.unique(t,return_inverse=True)
    return vs,f.reshape(t.shape)
pairs={k:(geom(a),geom(b)) for k,(a,b) in pairs.items()}
report={}
for c in m.clips:
    duration=max(m.clip_times(c))
    times=np.unique(np.r_[m.clip_times(c),np.linspace(0,duration,481 if c in ['Walking','Jog'] else int(duration*48)+2)])
    out={}
    for t in times:
        pts=m.skinned_positions(m.world(m.sample(c,t)))[0][0]
        for k,((ai,af),(bi,bf)) in pairs.items():
            a,b=pts[ai],pts[bi]
            d=out.setdefault(k,dict(gap_mm=1e5,intersections=0,t=0.))
            # Both vertex directions and edge/face crossing; report vertex-to-surface gap for clear surfaces.
            lower=np.linalg.norm(np.maximum(0,np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0))))
            if lower*1000>d['gap_mm']: continue
            inter=not lower and len(intersect_other(a,af,b,bf,True,True)[0])>0
            dist=0 if inter else 1000*np.sqrt(min(igl.point_mesh_squared_distance(a,b,bf)[0].min(),igl.point_mesh_squared_distance(b,a,af)[0].min()))
            if dist<d['gap_mm']: d.update(gap_mm=float(dist),t=float(t))
            d['intersections']+=int(inter)
    report[c]=out
    print(c,{n:(round(v['gap_mm'],2),v['intersections'],round(v['t'],3)) for n,v in out.items()},flush=True)
(P/'review/gates/clearance.json').write_text(json.dumps(report,indent=2))

assert not any(v["intersections"] for row in report.values() for v in row.values()), "See intersecting surface pairs"
