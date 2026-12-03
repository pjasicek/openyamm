"""Cross actual posed triangles on the copper caps, steel collars, mace, gauntlets and body at 192 Hz."""
from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT.parent/'claude_shared/floor')]
from glb_pose import Glb,Model
from shoulder_intersections import hit
# Original piece 7 is the connected right steel pauldron and scarf. The copper cap is immediately lateral.
# Identify both by welded component bounds on the reduced rest mesh; UV changes preserve every triangle corner.
def components(rest,tri):
    pts,inv=np.unique(rest.round(5),axis=0,return_inverse=True)
    parent=list(range(len(pts)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b,c in inv[tri]:
        root=find(a);parent[find(b)]=root;parent[find(c)]=root
    labels=np.array([find(i) for i in inv]);parts=[]
    for label in np.unique(labels):
        faces=tri[labels[tri[:,0]]==label];xyz=rest[faces.ravel()]
        parts.append((len(faces),xyz.min(0),xyz.max(0),faces))
    def by_shape(count,minx,maxy):
        return next(faces for ct,low,hi,faces in parts if ct==count and abs(low[0]-minx)<.02 and abs(hi[1]-maxy)<.02)
    return [compact_faces(by_shape(*shape)) for shape in ((245,-.22,1.45),(73,-.29,1.43),(101,-.01,1.46),(78,.15,1.43),(53,-.31,1.32),(57,.21,1.32),(1496,-.66,1.47))]
def compact_faces(tri):
    idx,inv=np.unique(tri,return_inverse=True)
    return idx,inv.reshape(-1,3)
def surface(v,part):
    ids,faces=part;pts=v[ids]
    return BVHTree.FromPolygons(pts.tolist(),faces.tolist(),all_triangles=True),pts[faces]
def crossings(a,b):
    cand=np.array(a[0].overlap(b[0]),int)
    if not len(cand):return 0
    ta,tb=a[1][cand[:,0]],b[1][cand[:,1]]
    return int(np.sum(hit(ta,tb)|hit(tb,ta)))
def gap(surface_a,surface_b):
    if crossings(surface_a,surface_b):return 0.
    vertices=np.unique(surface_a[1].reshape(-1,3),axis=0)
    return 1000*min(surface_b[0].find_nearest(pt)[3] for pt in vertices)
def run(file):
    g=Glb(file);m=Model(g);n={node['name']:i for i,node in enumerate(g.json['nodes'])}
    p=m.primitives[0];rest=p['positions'];tri=p['triangles'];bodypart=compact_faces(tri)
    ref=Model(Glb(ROOT/'work/before_rework/mm6_fgt.glb')).primitives[0]
    base=components(ref['positions'],ref['triangles']);armor=[]
    for ids,f in base:
        mask=np.isin(ref['triangles'][:,0],ids)&np.isin(ref['triangles'][:,1],ids)&np.isin(ref['triangles'][:,2],ids)
        armor.append(compact_faces(tri[mask]))
    centers=rest[tri].mean(1)
    griptri=(centers[:,0]<-.42)&(centers[:,1]<1.13)
    torso=compact_faces(tri[~griptri]); rglove=compact_faces(tri[griptri])
    weapon=Model(Glb(ROOT/'work/before_rework/mm6_fgt_mace.glb')).primitives[0]
    v=weapon['positions']; f=weapon['triangles']; notgrip=np.any((v[f,1]>.096)|(v[f,1]<-.0855),axis=1)
    mace=compact_faces(f);bare=compact_faces(f[notgrip])
    results={};s=n['Mace'];hand=n.get('B_R_Hand',n.get('Bip01 R Hand'))
    for c in m.clips:
        dur=max(m.clip_times(c));times=np.unique(np.r_[np.linspace(0,dur,int(np.ceil(dur*192))+1),m.clip_times(c)])
        row={'cap_support_max_mm':[0.,0.],'seam_gap_max_mm':[0.,0.],'samples':len(times),'shoulder':[],'mace_body':[],'mace_glove':[],'mace_floor_mm':10000,'socket_hand_range_m':[]}
        for t in times:
            w=m.world(m.sample(c,t)); posed=m.skinned_positions(w)[0][0];M=w[s];wp=v@M[:3,:3].T+M[:3,3]
            row['mace_floor_mm']=min(row['mace_floor_mm'],round(1000*wp[:,1].min(),2))
            row['socket_hand_range_m'].append(np.linalg.norm(M[:3,3]-w[hand,:3,3]))
            armor_surfaces=[surface(posed,surf) for surf in armor[:4]]
            shoulder=crossings(*armor_surfaces[:2])+crossings(*armor_surfaces[2:4])
            if len(row['socket_hand_range_m'])%4==1:
                under=surface(posed,armor[6])
                for i in range(2):
                    cap=armor_surfaces[2*i+1]
                    support=min(gap(cap,surface(posed,armor[4+i])),gap(cap,under))
                    row['cap_support_max_mm'][i]=max(row['cap_support_max_mm'][i],support)
                    row['seam_gap_max_mm'][i]=max(row['seam_gap_max_mm'][i],gap(cap,armor_surfaces[2*i]))
            if shoulder:row['shoulder'].append([round(float(t),4),shoulder])
            # During separation the handle legitimately passes between the opening fingers.
            separated=(c=='Dead') or (c=='Death' and row['socket_hand_range_m'][-1]>.19)
            loaded=surface(wp,mace)
            hits=crossings(loaded,surface(posed,torso))
            if hits:row['mace_body'].append([round(float(t),4),hits])
            hits=crossings(loaded if separated else surface(wp,bare),surface(posed,rglove))
            if hits:row['mace_glove'].append([round(float(t),4),hits])
        vals=row['socket_hand_range_m'];row['socket_hand_range_m']=[min(vals),max(vals)]
        results[c]=row;print(file.stem,c,[(k,len(row[k])) for k in ('shoulder','mace_body','mace_glove')],row['mace_floor_mm'],flush=True)
    return {'armor_faces':[len(f) for idx,f in armor],'clips':results}
if __name__=='__main__':
    jobs=[('before',ROOT/'work/before_rework/mm6_fgt.glb'),('candidate',ROOT/'export/mm6_fgt.glb')]
    if '--' in sys.argv:
        args=sys.argv[sys.argv.index('--')+1:];jobs=[(args[0],ROOT/args[1])]
    for tag,path in jobs:
        rows=run(path)
        (ROOT/f'review/gates/contacts-{tag}.json').write_text(json.dumps(rows,indent=2))
