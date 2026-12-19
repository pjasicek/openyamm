"""Grip in the moving shaft frame, for each loaded fist at 60 samples per second."""
from audit import *
from scipy.spatial import cKDTree
report={}
for role in clips:
    G=load_clip(role)
    for i,side in enumerate(sides):
        if not i and role!='Strike':continue
        samples=G if i else G[10:50]
        rr=rings[5*i:5*i+5]
        ids=np.arange(sleeves[i][-1][0],s['arms']+offset*(i+1))
        palm=ids[weights[ids,index[side+' Hand']]>.95]
        gaps=[];angle=[]
        for g in samples:
            v=skinning(g)
            shaft=g[index['B_Staff']]@bind[index['B_Staff']]
            w=apply(np.linalg.inv(shaft),v)[:,:2]
            gap=np.linalg.norm(w,axis=1)-13.8
            gaps.append([gap[ids].min(),gap[palm].min(),*(gap[np.ravel(r[-3:])].min() for r in rr)])
            normal=w[palm[np.argsort(gap[palm])[:8]]].mean(0)
            angle.append([safe_angle(normal,w[r[-1]].mean(0)) for r in rr])
        report[role+' '+side]=dict(samples=len(samples),worst_depth=float(np.round(-np.min(gaps),3)),
            max_gaps_mm=np.max(gaps,0).round(3).tolist(),min_wrap_deg=np.min(angle,0).round(2).tolist())
        assert np.min(gaps)>=-2
f=[]
for g in load_clip('Fidget')[65:122]:
    v=skinning(g)
    beard=cKDTree(v[np.unique(tri[tags=='Beard'])])
    f.append([beard.query(v[np.ravel(x)])[0].min() for x in rings[:2]])
report['chin_range_mm']=np.array([np.min(f,axis=0),np.max(f,axis=0)]).round(2).tolist()
report['rest_hip_mm']=width(skinning(load_clip('Standing')[0]),anchor(load_clip('Standing')[0],'Pelvis')[0]).round(2).tolist()
print(report['Standing R'],report['Strike L'],report['chin_range_mm'],report['rest_hip_mm'])
(out/'grip.json').write_text(json.dumps(report,indent=2))
