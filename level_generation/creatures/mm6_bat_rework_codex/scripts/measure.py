"""Between-key floor, ceiling, lip and wrist checks in the merged bindings' actual units."""
from common import *
from surface import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
import yaml
native=json.loads((P.parent/'mm6_bat/inventory.json').read_text())['bat']['variants']
tiers=[]; base=next(iter(native.values()))['actions']['standing']['frames'][0]['scale']
for i,r in enumerate(native.values()):
    n=481+i
    def row(table):return next(l.split('\t') for l in (REPO/f'assets_dev/engine/data_tables/{table}.txt').read_text().splitlines() if l.startswith(str(n)+'\t'))
    desc=row('monster_descriptors');stat=row('monster_data');s=r['actions']['standing']['frames'][0]['scale']
    tiers.append(dict(id=n,descriptor=desc[1],native_scale=s,model_scale=155*s/base,collision_height=int(desc[2]),collision_radius=int(desc[3]),descriptor_speed=int(desc[4]),move_speed=int(stat[13])))
save(P/'review/tiers.json',tiers)
def regions(m,a):
    dom=np.array([m.glb.json['nodes'][m.joints[x]]['name'] for x in a.j[np.arange(len(a.w)),a.w.argmax(1)]])
    v,iv=np.unique(a.xyz.round(6),axis=0,return_inverse=True);tri=iv[a.tri];e=np.vstack([tri[:,[0,1]],tri[:,[1,2]]])
    _,lab=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))),directed=False)
    return dict(wing_l=np.char.endswith(dom,'_L') & np.char.startswith(dom,'Finger'),
      wing_r=np.char.endswith(dom,'_R') & np.char.startswith(dom,'Finger'), trunk=np.char.startswith(dom,'Spine'),
      hind_feet=np.char.startswith(dom,'Shin') & (a.xyz[:,2]<-.14),
      front_claws=(abs(a.xyz[:,0])>.27)&(a.xyz[:,2]>.14)&(a.xyz[:,1]>.28),
      teeth=np.bincount(lab)[lab[iv]]==8,lip=(abs(a.xyz[:,0])<.032)&(a.xyz[:,2]>.202)&(a.xyz[:,1]<.232),
      membrane=np.char.startswith(dom,'Finger')|np.char.startswith(dom,'ForeArm'),
      wing_root=(abs(a.xyz[:,0])<.125)&(abs(a.xyz[:,0])>.048)&(a.xyz[:,2]>.035)&(a.xyz[:,2]<.14))
rec={}
for label,f in [('before',OLD),('after',OUT)]:
    m=Model(Glb(f));paths=surfaces(m);a=paths[0];reg=regions(m,a)
    joints=[m.glb.json['nodes'][i]['name'] for i in m.joints]
    weighted=[]
    for mesh in paths:
        mass=np.bincount(mesh.j[mesh.used].ravel(),weights=mesh.w[mesh.used].ravel(),minlength=len(joints))
        weighted.append(dict(zip(joints,mass.round(5).tolist())))
    rec[label]={'joint_support':weighted,'roles':{}}
    for c in m.clips:
        end=m.clip_times(c)[-1]
        keys=np.array(m.clip_times(c))
        times=np.unique(np.r_[np.linspace(0,end,round(end*192)+1),keys,(keys[1:]+keys[:-1])/2,.393 if c=='Attack' else 0])
        coords=[];bounds=[];contact=[];span=[];jaw=[]
        for t in times:
            pal=palette(m,c,t);v=a.skin(pal);coords.append({k:[v[mask,1].min(),v[mask,1].max()] for k,mask in reg.items()})
            contact.append([v[reg[x],2].max() for x in ['teeth','lip']])
            span.append(v[:,0].max()-v[:,0].min());bounds.append([v[:,1].min(),v[:,1].max()])
        Y=np.array(bounds);A=np.array(contact);sets={k:np.array([x[k] for x in coords]) for k in reg}
        part=dict(samples=len(times),range_m=[Y[:,0].min(),Y[:,1].max()],span_m=[min(span),max(span)],region_ranges_m={k:[a[:,0].min(),a[:,1].max()] for k,a in sets.items()},tiers={})
        for row in tiers:
            scale=row['model_scale'];ext=Y*scale
            part['tiers'][row['descriptor']]=dict(min_floor=ext[:,0].min(),peak=ext[:,1].max(),ceiling_excess=max(0,ext[:,1].max()-row['collision_height']),regions={k:[a[:,0].min()*scale,a[:,1].max()*scale] for k,a in sets.items()})
        if c=='Attack':
            at=times.tolist().index(.393);part['strike']={x:{'release_z':A[at,i],'reach_from_entry':A[at,i]-A[0,i],'peak_z':A[:,i].max(),'peak_s':times[A[:,i].argmax()]} for i,x in enumerate(('ivory_cones','lip'))}
        if c=='Fly':
            vr=a.skin(palette(m,c,0));ve=a.skin(palette(m,c,end))
            part['closed_surface_max']=float(np.max(np.linalg.norm(vr-ve,axis=1)))
            part['extreme_times_s']=[times[np.argmax(Y[:,1])],times[np.argmin(Y[:,0])],times[np.argmax(span)]]
        rec[label]['roles'][c]=part
    rec[label]['settle_error_m']=float(np.linalg.norm(a.skin(palette(m,'Death',1))-a.skin(palette(m,'Dead',0)),axis=1).max())
    rec[label]['regions_vertices']={k:int(v.sum()) for k,v in reg.items()}
save(P/'review/clearances.json',rec)
