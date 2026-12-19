"""Separate attachment. Origin at the rod grip, ring axes in the original local frame."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from mesh import *
from check import topology
from mathutils import Matrix

bpy.ops.wm.read_factory_settings(use_empty=True)
profile=[(-1082,11),(-1079,15),(-1056,16),(-1051,16),(-1048,11.8),
         (-318,12.7),(-316,17),(-312,19),(-302,19),(-298,15.5125),
         (-56,15.5125),(56,15.5125),(289,15.7),(294,21),(303,24),
         (326,24),(337,16),(340,11),(351,11),(373,11),(388,11),(406,11),(418,11)]
prev=[]
for z,r in profile:
    # At the palm the inscribed polygon differs from the gauge by at most 0.133 mm.
    row=ring(24 if abs(z)==56 else 8,lambda a:(r*cos(a),r*sin(a),z))
    if not prev:
        cap(row,'Gold')
        sharp(row,True)
    elif z in (373,406):
        for i in (1,2,5,6):
            face('Gold',prev[i],prev[i+1],row[i+1],row[i])
        for i,side in [(0,1),(4,-1)]:
            last=[prev[i-1],prev[i],prev[i+1],row[i+1],row[i],row[i-1]]
            w=56 if z==373 else 59.5
            for x,h in [(16,9),(w-4,12.6),(w,9.5)]:
                q=[xyz((side*x,side*y,z-(11 if z==373 else 9)+v*h)) for y,v in
                   [(-9,-.81),(0,-1),(9,-.81),(9,.81),(0,1),(-9,.81)]]
                join(last,q,'Gold',True)
                if x>16:sharp(q,True)
                last=q
            cap(q,'Gold')
    else:
        if z in (-318,-1048,289,340):sharp(prev,True)
        join(prev,row,'Wood' if z==-318 else 'Gold',True)
    prev=row
# Omit the underside of the ring where the stem enters it.
torus=[]
for i in range(20):
    a=tau*i/20
    row=[]
    for j in range(8):
        if i==0 and j==0:
            row.append(None)
            continue
        b=tau*j/8
        row.append(xyz(((47.5+12.5*cos(b))*sin(a),11.25*sin(b),470.5-(37+12.5*cos(b))*cos(a))))
    torus.append(row)
for i,r in enumerate(torus):
    s=torus[i-1]
    for j in range(8):
        q=(s[j-1],s[j],r[j],r[j-1])
        if None not in q:face('Gold',*q)
a,b,c=torus[-1],torus[0],torus[1]
join(prev,[c[0],c[1],b[1],a[1],a[0],a[-1],b[-1],c[-1]],'Gold',True)
rotation=Matrix.Rotation(radians(-30.363),3,'Z')
for k,v in enumerate(V):V[k]=rotation@v
ob=build()
ob.name=ob.data.name='Staff'
ob['socket_z_m']=.4705
ob['grip_radius_m']=.0155125
for m in ob.data.materials:
    shade=.19 if m.name=='Wood' else .51
    m.diffuse_color=(shade,shade,shade,1)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
stats=topology(ob.data)
stats.update(grip_radius_mm=15.5125,socket_mm=470.5,roll_degrees=-30.363)
assert stats['triangles']<=900 and stats['connected']
assert all(stats[k]==0 for k in ('self_intersections','nonmanifold_edges','nonmanifold_vertices','reversed_triangles','zero_area'))
(P/'work/staff.json').write_text(json.dumps(stats,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/cle_staff_astra.blend'))
