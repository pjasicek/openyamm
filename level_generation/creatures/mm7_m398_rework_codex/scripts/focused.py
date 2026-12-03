"""Measure registered shaft/plate intersections separately from all other arrow collisions."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/gates'))
import run_gates as gate
config=json.loads((P/'gates.json').read_text())
anchors=json.loads((P/'review/metrics/arrow-anchors.json').read_text())
b=gate.Glb(P/'export/mm7_m398.glb')
report=gate.Report(config)
body=gate.load_meshes(b)
props=gate.load_props(config,P,b,report)
result=[]; duplicates={}

def intersect(first,second):
    pts=[]
    for a,c in [(first,second),(second,first)]:
        e=c[1]-c[0]; h=c[2]-c[0]; n=np.cross(e,h)
        for x,y in zip(a,np.roll(a,-1,axis=0)):
            den=(y-x)@n
            if abs(den)<1e-12: continue
            t=((c[0]-x)@n)/den
            if not -.0001<=t<=1.0001: continue
            p=x+t*(y-x)
            q=p-c[0]; u=np.cross(q,h)@n/(n@n); v=np.cross(e,q)@n/(n@n)
            if u>=-.0001 and v>=-.0001 and u+v<=1.0001: pts.append(p)
    return pts

for mesh in body:
    sig=hashlib.sha256(b''.join(a.tobytes() for a in [mesh.vertices,mesh.faces,mesh.weights,mesh.joints])).hexdigest()
    if sig in duplicates: continue
    duplicates[sig]=mesh.label
    gate.configure_mesh(mesh,config,report)
    level=int(mesh.label[-1])
    sw=props[0]['meshes'][level]; sw_local=gate.transform(np.linalg.inv(gate.C),sw.rest)
    solid=gate.Surface(mesh,mesh.solid)
    chest=mesh.weight(['Bip01 Spine*','Bip01 Neck','Bip01 Pelvis','Arrows','ArrowsFlank'])>.52
    chest_surface=gate.Surface(mesh,chest)
    arrows=[]
    for prop in props[1:]:
        nd=prop['node']; ar=prop['meshes'][level]
        ref=anchors[nd]; tri=np.array(ref['reference_triangle'])
        bind=gate.transform(gate.C,np.array(ref['plate_bary'])@tri)
        arrows.append((nd,ar,gate.transform(np.linalg.inv(gate.C),ar.rest),np.array(ref['axis']),bind))
    for clip,anim,start,end in b.clips():
        times=gate.sample_grid(start,end,48); poses=b.pose(anim,times)
        rows=[dict(clip=clip,lod=mesh.label,node=nd,samples=len(times),plate_contact_frames=0,
                   worst_plate_gap_mm=0.,max_stray_depth_mm=0.,stray_intersections=0,sword_intersections=0,
                   worst_plate_depth_mm=0.,first_stray=None) for nd,*_ in arrows]
        for t,w in zip(times,poses):
            points=mesh.posed(w); geom=solid.build(points); target=chest_surface.build(points)
            ws=w[b.names['Sword']]; sp=gate.transform(ws,sw_local)
            sword_tree=BVHTree.FromPolygons(sp.tolist(),sw.faces.tolist(),all_triangles=True)
            for row,(nd,ar,local,axis,anchor_bind) in zip(rows,arrows):
                wa=w[b.names[nd]]; d=wa[:3,:3]@axis
                pts=gate.transform(wa,local); tree=BVHTree.FromPolygons(pts.tolist(),ar.faces.tolist(),all_triangles=True)
                row['sword_intersections']+=len(sword_tree.overlap(tree))
                origin=wa[:3,3]
                seat=target.tree.find_nearest(Vector(origin))
                row['worst_plate_gap_mm']=max(row['worst_plate_gap_mm'],float(seat[3])*1000)
                contact=False
                for bi,pi in geom.tree.overlap(tree):
                    bv=mesh.weld_first[solid.faces[bi]]
                    hits=intersect(points[bv],pts[ar.faces[pi]])
                    if not hits: continue
                    # A valid mount is both on the small registered rest-space patch and at the inner shaft end.
                    bt=points[bv]; E=np.stack([bt[1]-bt[0],bt[2]-bt[0]],axis=1)
                    uv=np.linalg.lstsq(E,(np.asarray(hits)-bt[0]).T,rcond=None)[0]
                    rest=mesh.rest[bv]; rb=rest[0]+(rest[1:]-rest[0]).T.dot(uv).T
                    good=(chest[bv].all() and np.linalg.norm(rb-anchor_bind,axis=1).max()<=.042 and
                          np.linalg.norm(np.asarray(hits)-origin,axis=1).max()<=.042)
                    if good:
                        contact=True
                    else:
                        row['stray_intersections']+=1
                        if row['first_stray'] is None:
                            row['first_stray']=dict(t=float(t),distance_m=float(np.linalg.norm(np.asarray(hits)-origin,axis=1).max()),
                                bind_m=float(np.linalg.norm(rb-anchor_bind,axis=1).max()),face=bv.tolist(),
                                bones=[mesh.bone_names[j] for j in mesh.joints[bv,mesh.weights[bv].argmax(1)]])
                row['plate_contact_frames']+=int(contact)
                signed,nearest=geom.signed(pts)
                for i in np.flatnonzero(signed<0):
                    bv=mesh.weld_first[solid.faces[nearest[i]]]
                    allowed=chest[bv].all() and np.linalg.norm(pts[i]-origin)<=.042
                    key='worst_plate_depth_mm' if allowed else 'max_stray_depth_mm'
                    if key=='worst_plate_depth_mm' and -signed[i]*1000>row[key]:
                        row['worst_plate_sample']=dict(time=float(t),shaft_local=local[i].tolist(),
                            bind_distances_mm=(np.linalg.norm(mesh.rest[bv]-anchor_bind,axis=1)*1000).round(2).tolist(),
                            bones=[mesh.bone_names[j] for j in mesh.joints[bv,mesh.weights[bv].argmax(1)]])
                    row[key]=max(row[key],float(-signed[i])*1000)
        result+=rows
    print('MOUNT',mesh.label,[(nd,sum(r['stray_intersections'] for r in result if r['lod']==mesh.label and r['node']==nd)) for nd,*_ in arrows],flush=True)
aliases={}
for mesh in body:
    sig=hashlib.sha256(b''.join(a.tobytes() for a in [mesh.vertices,mesh.faces,mesh.weights,mesh.joints])).hexdigest()
    aliases[mesh.label]=duplicates[sig]
(P/'review/metrics/arrow-mounts.json').write_text(json.dumps(dict(body_sha256=b.sha256,identical_geometry=aliases,rows=result),indent=2)+'\n')
