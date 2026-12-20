"""Generate and validate the neutral Mep master. Run with rebuild.sh."""
import sys,json,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'scripts'),str(P.parent/'mm6_pmn2_astra/scripts')]
from coat import *
from portrait_baa import head,finish
from sandals import legs
from check import topology,check_digits
import fairing
args=sys.argv[sys.argv.index('--')+1:]
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
neck=head(work)
sections['head']=len(V)
height=175/103.127492
for v in V:
    v.z+=height*1000-1800
    v.y-=6
    above=np.clip((v.z-1450)/30,0,1)
    v.y-=(v.y+23)*.082*above
    v.y+=8.2*exp(-((v.z-1677)/12)**2)
    if v.y>0 and v.z<1530:
        v.x*=1+.018*np.clip((1530-v.z)/35,0,1)*np.clip(v.y/25,0,1)
holes,waist=torso(neck)
legs(waist)
paths=sleeves(holes)

(work/'sections.json').write_text(json.dumps(sections))
ob=build()
ob.name=ob.data.name='Mep'
me=ob.data
for m in me.materials:
    tone={'Hair':.49,'Beard':.49,'Moustache':.57,'Brow':.67,'Face':.39,'Neck':.34,
          'Shin':.34,'Arm':.34,'Hand':.34,'Foot':.34,'Ear':.34,'Eye':.58,'Pupil':.013,
          'Lash':.08,'Iris':.055,'Limbus':.024,'Sash':.21,'Button':.18,'Trousers':.27,
          'Roll':.29,'Strap':.17,'Wrap':.52,'Tail':.52,'Coat':.51,'Sleeve':.51}.get(m.name,.42)
    m.diffuse_color=(tone,)*3+(1,)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
def surface():
    me.update()
    me.calc_loop_triangles()
    return (np.array([v.co*1000 for v in me.vertices]),np.array([tuple(t.vertices) for t in me.loop_triangles]),
            np.array([parts[t.polygon_index] for t in me.loop_triangles]))
def fair_surface():
    v,t,tags=surface()
    keep=np.isin(tags,['Wrap','Hair','Beard','Arm','Sleeve','Neck','Trousers','Shin','Coat','Cuff'])
    x,y,z=v[t].mean(axis=1).T
    keep|=(tags=='Face')&(((np.abs(x)>31)&(z<1563))|(z<1497))
    t,tags=t[keep],tags[keep]
    groups=fairing.pairs(v,t,tags,creases)
    return v,t,tags,fairing.angles(v,t,groups)
def relax():
    for _ in range(9):
        v,t,tags,angles=fair_surface()
        if not any(g['over_35'] for g in angles.values()):return angles
        np.savez(work/'form.npz',v=v,tri=t,tags=tags,sharp=sorted(creases),free=np.unique(t))
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
        for k,pos in enumerate(np.load(work/'form.npy')):
            V[k]=Vector(pos)
            me.vertices[k].co=V[k]/1000
    raise ValueError(f'Excessive smooth dihedrals {angles}')

relax()
# Give the beard depth behind the chin and settle the locks toward the nape.
for k,v in enumerate(V[:sections['head']]):
    x,y,z=v
    if y<-68 and z<1472:
        v.y+=10*exp(-((y+81)/26)**2-((z-1433)/29)**2)
    if 0<y<59 and z<1540:
        weight=exp(-((z-1494)/29)**2-((y-37)/26)**4)*np.clip(y/20,0,1)
        v.z-=(7+4*exp(-((abs(x)-39)/13)**2))*weight
        v.x*=1-.077*weight
        v.y+=2*weight
    me.vertices[k].co=v/1000
angles=relax()
finish(me)
v,t,tags=surface()
normals=np.array([n.vector for n in me.corner_normals])
loops=np.array([tuple(t.loops) for t in me.loop_triangles])
np.savez(work/'surface.npz',v=v,tri=t,tags=tags,n=normals[loops],sharp=sorted(creases))
(work/'rings.json').write_text(json.dumps(paths))
stats=topology(me)
stats["dihedrals"]=angles
stats["tips_after_cuts"]=check_digits(me,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
stats["digit_lengths_mm"]=[float(np.linalg.norm(np.diff(np.array(V)[r].mean(1),axis=0),axis=1).sum()) for r in paths]
stats["shortest_edge_mm"]=min((me.vertices[a].co-me.vertices[b].co).length*1000 for a,b in (e.vertices for e in me.edges))
stats['min_triangle_mm2']=min(t.area*1e6 for t in me.loop_triangles)
stats['material_triangles']=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles))
print(stats['material_triangles'])
stats['landmarks_mm']={k:list(V[i]) for k,i in marks.items()}
stats['landmark_vertices']=marks
(work/'mesh.json').write_text(json.dumps(stats,indent=2))

if 'draft' not in args:
    assert all(x>0 for x in stats['component_volumes_m3'])
    assert stats['connected'] and stats['triangles']<=12000
    assert all(stats[k]==0 for k in ('inside_faces','nonmanifold_edges','reversed_triangles','nonmanifold_vertices',
               'loose','inconsistent','zero_area','self_intersections'))
    assert not any(g['over_35'] for g in angles.values())
    assert abs(stats['height_m']-height)<.0002 and stats['floor_m']==0
    from mathutils import Quaternion
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
            space.region_3d.view_distance=2.86
            space.region_3d.view_location=(0,0,.94)
            space.region_3d.view_rotation=Quaternion((0,0,1),-.42)@Quaternion((1,0,0),1.54)
            space.region_3d.view_perspective='ORTHO'
    name=str(work/'mep_astra.blend')
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=name)
    bpy.ops.wm.open_mainfile(filepath=name)
    ob=bpy.context.active_object
    assert len(bpy.data.objects)==1 and ob.name=='Mep' and not ob.data.uv_layers
    assert not bpy.data.armatures and not ob.modifiers and not ob.animation_data
    assert len(ob.data.loop_triangles)==stats['triangles']
    assert np.allclose([vtx.co*1000 for vtx in ob.data.vertices],v,atol=.0002)
    assert np.array_equal([tuple(tr.vertices) for tr in ob.data.loop_triangles],t)
    assert not any(poly.hide for poly in ob.data.polygons)
