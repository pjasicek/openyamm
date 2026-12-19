"""Verify the actual on-disk models in metres, independently of construction."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from check import *
import fairing
work=P/'work'
results={}
for file,name in [('cle_staff_astra','Staff'),('cle_astra','Cleric')]:
    bpy.ops.wm.open_mainfile(filepath=str(work/(file+'.blend')))
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==1 and ob.name==name and ob.type=='MESH'
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    me=ob.data
    assert not me.uv_layers and not me.shape_keys
    assert np.allclose(np.array(ob.matrix_world),np.eye(4))
    V[:]=[v.co*1000 for v in me.vertices]
    parts[:]=[me.materials[f.material_index].name for f in me.polygons]
    assert not me.validate(verbose=True,clean_customdata=False)
    s=results[name]=topology(me)
    assert min(s['component_volumes_m3'])>0
    assert not any(s[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                   'loose','inconsistent','zero_area','self_intersections'))
    if name=='Staff':
        assert s['connected'] and s['triangles']<=900 and (s['floor_m'],s['height_m'])==(-1.082,.52)
        radii=[v.xy.length for v in V if abs(v.z)<57]
        assert len(radii)==48 and np.allclose(radii,15.5125,atol=.0001)
        continue
    assert (s['height_m'],s['floor_m'])==(1.578,0.) and s['triangles']<=12000
    assert me.has_custom_normals
    paths=json.loads((work/'rings.json').read_text())
    s['tips']=check_digits(me,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
    scale=1578/1750
    surface=np.load(work/'surface.npz')
    assert np.max(np.abs(surface['v']*scale-np.array(V)))<.001
    tri=np.array([list(t.vertices) for t in me.loop_triangles])
    tags=np.array([parts[t.polygon_index] for t in me.loop_triangles])
    assert np.array_equal(tags,surface['tags'])
    s['different_triangles']=int(np.any(tri!=surface['tri'],axis=1).sum())
    section=json.loads((work/'sections.json').read_text())
    def fit(groups,rows):
        tree=BVHTree.FromPolygons(V,tri[np.isin(tags,groups)].tolist(),all_triangles=True)
        a=[tree.find_nearest(V[i])[3] for row in rows for i in row]
        return [round(min(a),3),round(max(a),3)]
    def rails(tag,n,offsets):
        start=int(tri[tags==tag].min())
        return [range(start+j,start+j+n) for j in offsets]
    gap=s['seat_mm']=dict(
        collar=fit(['Neck'],[[section['pairs'][str(i)] for i in r] for r in section['cape'][:2]]),
        belt=fit(['Tunic','Trousers','Skirt','Binding'],rails('Belt',20,[40,60])),
        buckle=fit(['Belt'],rails('Brass',8,[0,24])),
        tail=fit(['Skirt'],[r[:2] for r in section['tongue'][3:]]))
    print(gap)
    assert gap['collar'][0]>=4 and gap['collar'][1]<=9
    assert gap['belt'][1]<=3 and max(gap['buckle'][1],gap['tail'][1])<=5
    edges=fairing.pairs(np.array(V),tri,tags,set(map(tuple,surface['sharp'])))
    s['hair']=fairing.angles(np.array(V),tri,{'Hair':edges['Hair']})['Hair']
    assert s['hair']['over_35']==0
    s['min_area_mm2']=min(t.area*1e6 for t in me.loop_triangles)
    print(s['hair'],s['different_triangles'],s['min_area_mm2'])
(work/'verified.json').write_text(json.dumps(results,indent=2))
