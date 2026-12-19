"""Audit upload UVs after GLB precision and axis conversion, including intra-chart overlaps."""
from inputs import *
import shapely
out=P/'review/s3'
for name in sys.argv[1:] or ('head','body'):
    m=Glb(work/(name+'.glb'))
    primitive=m.json['meshes'][0]['primitives'][0]
    idx=m.accessor(primitive['indices']).astype(int).reshape(-1,3)
    uv=m.accessor(primitive['attributes']['TEXCOORD_0'])[idx].astype(float)
    uv[:,:,1]=1-uv[:,:,1]
    d=np.linalg.det(uv[:,1:]-uv[:,:1])*.5
    shapes=shapely.polygons(uv)
    i,j=shapely.STRtree(shapes).query(shapes)
    i,j=i[i<j],j[i<j]
    overlaps=shapely.area(shapely.intersection(shapes[i],shapes[j]))
    hit=overlaps>1e-14
    report=dict(min_signed_area=float(d.min()),flips=int((d<0).sum()),overlaps=int(hit.sum()),
                max_intersection=float(overlaps.max()),pairs=np.stack([i[hit],j[hit]],1).tolist())
    print(name,str(report)[:370])
    (out/(name+'_overlap.json')).write_text(json.dumps(report,indent=2))
    assert d.min()>0 and not hit.any()
    stats=json.loads((out/(name+'_quality.json')).read_text())
    assert stats['atlas_pct']>=65 and stats['stretch_p90']<=1.5
    assert stats['spread']<=1.3 and stats['fragment_surface_pct']<=3 and not stats['zero_area']
    if name=='body':assert abs(stats['hand_density_factor']-1.5)<.01
