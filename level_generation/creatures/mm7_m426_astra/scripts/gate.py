"""Final stage 1 checks on the master, its projections and the reopened pose studies."""
from studies import *
from collections import Counter
import hashlib
import profile_fit as fit
from scipy.spatial import cKDTree

def slice_at(tri,z):
    a=tri
    b=np.roll(tri,1,1)
    m=(a[:,:,2]<z)!=(b[:,:,2]<z)
    x,y=a[m],b[m]
    return (x+(y-x)*((z-x[:,2])/(y[:,2]-x[:,2]))[:,None]).reshape(-1,2,3)
def widths(tri,z):
    seg=slice_at(tri,z)
    q=seg.reshape(-1,3)
    front=q[:,1].min()
    vals=[]
    for d in [40,55,70]:
        a,b=seg.transpose(1,0,2)
        m=(a[:,1]<front+d)!=(b[:,1]<front+d)
        x,y=a[m],b[m]
        width=x[:,0]+(y[:,0]-x[:,0])*(front+d-x[:,1])/(y[:,1]-x[:,1])
        assert len(width)>=2 and width.min()<0<width.max(),(z,d,width)
        vals.append(np.ptp(width))
    return np.round([z,front,*vals],2).tolist()

def proud(p):
    t=V[T[tags=='Skin']]
    a,b,c=t.transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    hits=[]
    for q in p:
        d=((q-a)*n).sum(1)
        inside=np.ones(len(t),bool)
        # At a convex crease the nearest point can be on the edge of both triangles.
        edge=np.full(len(t),np.inf)
        for u,w in [(a,b),(b,c),(c,a)]:
            v=w-u
            inside&=((np.cross(v,q-u)*n).sum(1)>=0)
            amount=np.clip(((q-u)*v).sum(1)/(v*v).sum(1),0,1)
            edge=np.minimum(edge,np.linalg.norm(q-u-amount[:,None]*v,axis=1))
        hits.append(np.where(inside,abs(d),edge).min())
    return np.round([min(hits),max(hits)],4).tolist()

stats=json.loads((work/'mesh.json').read_text())
master=work/'m426_astra.blend'
stats['master_sha256']=hashlib.sha256(master.read_bytes()).hexdigest()
stats['trials']=json.loads((out/'contacts.json').read_text())
stats['grip']=json.loads((out/'grip.json').read_text())
stats['iou']={}
stats['landmarks']={}
for key,entry in json.loads((work/'projection.json').read_text()).items():
    stats['iou'][key]=entry['iou']
    if int(key)>=6:
        stats['landmarks'][key]=entry['landmarks']
face=V[T[np.isin(tags,['Face','Lip'])]]
stats['face_mm']={name:widths(face,V[marks[k],2]-dh) for name,k,dh in
                  [('cheek','eye',22),('mouth','seam',0),('jaw','seam',15),('low_jaw','seam',24)]}
print('Face z, front y and widths at 40, 55, 70 mm',stats['face_mm'])
mirrored=cKDTree(V).query(V*[-1,1,1])[0]
stats['mirror_p99_max_mm']={k:np.round(np.percentile(mirrored[np.unique(T[tags==k])],[99,100]),5).tolist()
                            for k in stats['parts']}
lengths=[]
for path in sections['paths']:
    centres=[V[row].mean(0) for row in path]
    lengths.append(float(np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()))
stats['digit_lengths_mm']=lengths
stats['ratios']=np.round(np.array(lengths[:5])/lengths[2],4).tolist()
stats['female_ratios']=[.8244,.9071,1.,.9415,.7684]
print('Digit lengths',lengths,'ratios',stats['ratios'])
a,b=V[sections['cloak']],V[sections['lining']]
thickness=np.linalg.norm(a-b,axis=2)
edges=np.r_[thickness[0],thickness[-1],thickness[1:-1,0],thickness[1:-1,-1]]
turn=V[np.array(sections['turn']).reshape(2,2,4,3)]
edges=np.r_[edges,np.linalg.norm(turn[:,0,:,0]-turn[:,1,:,0],axis=2).ravel()]
stats['edge_thickness_mm']=np.round([edges.min(),np.median(edges),edges.max()],4).tolist()
bands=np.vstack([np.linalg.norm(layer[5:,[0,-1]]-layer[5:,[1,-2]],axis=2) for layer in (a,b)])
stats['border_width_mm']=np.round([bands.min(),bands.max()],3).tolist()
print('Front border',stats['border_width_mm'])
assert 35<=bands.min() and bands.max()<=40
stats['roll_mm']=round(float(thickness[:4].max()),2)
stats['hem_variation_mm']=round(float(np.ptp(V[sections['gown'][-1],2])),2)
leg=V[np.unique(T[tags=='Leg'])]
stats['heel_mm']=round(float(V[np.unique(T[tags=='Foot']),1].max()-leg[leg[:,2]<120,1].max()),2)
# The revised collar is constrained by height above the trapezius in audit_shape.
assert 20<=stats['hem_variation_mm']<=35 and 18<=stats['heel_mm']<=25
depths={1480:(100,125),1440:(85,100),1400:(80,95),1350:(75,90),1300:(65,80),1250:(45,60)}
stats['hair_sections']=fit.slices(V,[1560,1520,*depths])
for z,(lo,hi) in depths.items():
    assert lo<=stats['hair_sections'][str(z)][2]<=hi,z
stats['centre_gap_mm']={}
for key in ['rest']+[k for k in cases if k.startswith('neck')]:
    v=V if key=='rest' else trial(key)
    gaps=[fit.section(v,'Hair',z,0)[0]-fit.section(v,('Cloak','Border','Binding'),z,0)[1] for z in range(1211,1425)]
    stats['centre_gap_mm'][key]=np.round([min(gaps),max(gaps)],3).tolist()
    assert np.isfinite(gaps).all() and min(gaps)>=0 and max(gaps)<=6,(key,min(gaps),max(gaps))
print('Hair gap along centre',stats['centre_gap_mm'])
stats['hair_iou']={i:fit.back(i) for i in (2,9)}
stats['profile_error_mm']={i:fit.outline(i) for i in (8,10)}
assert min(stats['hair_iou'].values())>=.9 and max(stats['profile_error_mm'].values())<=12
chain=V[np.unique(T[tags=='Chain'])]
stats['chain_end_gaps_mm']=np.linalg.norm(chain[[1,-2]]-b[0,[-1,0]],axis=1).round(5).tolist()
stats['chain_vertex_relief_mm']=proud(chain)
stats['sole_points']=[]
for leg in sections['legs']:
    flat=V[leg][V[leg,2]<.01]
    assert np.ptp(flat[:,1])>=205 and len(flat)>20
    stats['sole_points'].append(len(flat))
stats['sole_heights_mm']={}
for key in ('carry','stride','knee'):
    height=[]
    for j,leg in enumerate(sections['legs']):
        z=trial(key)[leg,2][V[leg,2]<.01]
        assert np.ptp(z)<.01
        if key!='knee' or j==1:assert abs(z.mean())<.01
        height.append(round(float(z.mean()),3))
    stats['sole_heights_mm'][key]=height
stats['staff_head_mm']={k:np.ptp(staff['v'][staff['tri'][staff['tag']==k]],axis=(0,1)).round(2).tolist()
                        for k in ('Wing','Crystal')}
assert 50<=stats['staff_head_mm']['Wing'][1]<=60 and 48<=stats['staff_head_mm']['Crystal'][0]<=55
stats['staff_parts']=dict(Counter(staff['tag'].tolist()))
stats['staff_triangles']=len(staff['tri'])
stats['staff_length_mm']=round(float(np.ptp(staff['v'][:,2])),2)
stats['staff_grip_radius_mm']=np.linalg.norm(staff['v'][staff['v'][:,2].round()==77,:2],axis=1).round(3).tolist()
print('Cloth and clasp',stats['edge_thickness_mm'],stats['chain_end_gaps_mm'],stats['chain_vertex_relief_mm'])
print('Staff',stats['staff_parts'])
assert stats['parts']==Counter(tags.tolist()) and stats['triangles']==len(T)<=12000
assert stats['height_m']==1.77 and stats['floor_m']==0
assert len(stats['components'])==7 and min(stats['component_volumes_m3'])>0
for k in ('hair_inside','inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
          'inconsistent','loose','zero_area','self_intersections','open_hair_edges','midline_duplicates'):
    assert stats[k]==0,k
assert stats['dihedral'] and all(t['maximum_deg']<=35 for t in stats['dihedral'].values())
assert len(stats['digit_branch_sizes'])==10 and np.allclose(lengths[:5],lengths[5:],atol=.01)
assert max(abs(np.subtract(stats['ratios'],stats['female_ratios'])))<=.035
assert len(staff['tri'])<=700 and stats['staff_grip_radius_mm']==[12]*8
assert edges.min()>=8 and edges.max()<=15
assert max(stats['chain_end_gaps_mm'])<.05 and max(stats['chain_vertex_relief_mm'])<=4
assert 0<=stats['grip']['shaft_min_mm']<=stats['grip']['palm_mm']<=1 and stats['grip']['front_cover_pct']>=35
assert len(stats['trials'])==15 and all(t['intersections']==0 for t in stats['trials'].values())
assert len(stats['iou'])==10 and len(stats['landmarks'])==5
for key,value in stats['iou'].items():
    assert value>=(.90 if int(key)<5 else .93),(key,value)
for key,data in stats['landmarks'].items():
    assert len(data)>=30 and max(p['error_pct'] for p in data.values())<=2.5,key
pictures=('body body_overlay head_pairs head_overlay close lineup standing hands feet fist fist_right wand '
          'neck_trial arm_trial leg_trial leg_cut shoulder_hang shoulder_carry shoulder_overhead shoulder_wide').split()
pictures.extend('features_%02d'%i for i in range(6,11))
pictures.extend('s1b/'+k for k in ('front','side','back','costume','hair'))
for stem in pictures:
    f=out/(stem+'.png')
    assert f.stat().st_mtime>=master.stat().st_mtime,stem
    with Image.open(f) as im:
        if stem.startswith('s1b/'):assert im.height>=1400
        im.verify()
(out/'gate.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
print('Stage 1 passed',stats['master_sha256'])
