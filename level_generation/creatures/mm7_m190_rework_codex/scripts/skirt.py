"""MM9 dwarf's exterior-skirt test, on both identified MM7 garment meshes and every actual thigh vertex."""
from contacts import *

def measure(file):
    m=Model(Glb(file));p=m.primitives[0];pos=p['positions'];tri=p['triangles']
    _,ref,ft=primitive(Glb(OLD));fc,_=components(ref,ft)
    if file==OLD:lab=fc;rest=pos
    else:
        d=np.load(P/'work/mesh0.npz');corners=d['pos'][d['tri']]
        rest=np.zeros_like(pos);rest[tri]=corners
        _,vc=components(ref,ft);_,ids=cKDTree(ref).query(rest);lab=vc[ids][tri[:,0]]
    leg=np.unique(tri[lab==9]);f=tri[np.isin(lab,[6,10])]
    pt=rest[f];n=normalize(np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]))
    r=pt.mean(1)-[0,0,.03];r[:,1]=0
    f=f[((n*r).sum(1)>0)&(abs(n[:,1])<.6)]
    notes=json.loads((MET/'contacts.json').read_text()) if file==OUT else {}
    result={}
    for role in m.clips:
        dur=max(m.clip_times(role))
        extra=[x[1] for key,x in notes.get(role,{}).items() if key.endswith('poke_cm') or key=='single_layer_open_ray_cm']
        # Include every authored key and the observed near-knee/hem phase in the revised walk.
        keys=m.clip_times(role) if role in ('Walking','Walk2','Running','Sprint') else []
        observed=[dur*28/42] if role=='Walk2' else []
        ts=np.unique(np.r_[np.arange(0,dur,1/48),dur,extra,keys,observed]);worst=0.;time=0.;found=0;edge=0.
        for t in ts:
            w=m.world(m.sample(role,t));pts=m.skinned_positions(w)[0][0]
            sd,gap,idx,interior=signed(pts[leg],pts[f],24,inside=True)
            poke=np.where((sd>.98*gap)&(gap<.20)&(sd>.002),sd,0)
            edge=max(edge,float(np.max(np.where(interior,0,poke))))
            poke=np.where(interior,poke,0)
            if poke.max()>0:found+=1
            if poke.max()>worst:worst=float(poke.max());time=t
        result[role]=dict(max_cm=round(worst*100,3),seconds=round(time,4),frames=found,sampled=len(ts),open_edge_clearance_cm=round(edge*100,3))
    return result

if __name__=='__main__':
    save(MET/'skirt.json',{'method':'Nearest exterior triangle on both overlapping garment layers; excludes rolled undersides and open-edge tangents. 48 Hz, 2 mm threshold, all thigh vertices. Adapted from mm9_dwarf_claude/scripts/skirt_gate.py.',
         'installed':measure(OLD),'candidate':measure(OUT)})
