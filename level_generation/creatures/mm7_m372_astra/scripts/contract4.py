"""Audit only the candidate, using proposed rows for both worlds."""
from level_view import *
import yaml, re,hashlib
from floor_audit import audit
from scipy.sparse import coo_matrix,csgraph
from bind import animation_path
old=Glb(animation_path)
assert doc['nodes']==old.json['nodes'] and doc['skins']==old.json['skins']
assert doc['nodes'][-1]==dict(name='M372',skin=0,mesh=0)
assert len(doc['skins'][0]['joints'])==105
assert {'B_Spine','B_Neck','B_Head'}<={n['name'] for n in doc['nodes']}
assert np.array_equal(glb.accessor(0),old.accessor(0))
for a,b in zip(doc['animations'],old.json['animations'],strict=True):
    assert a['channels']==b['channels'] and a['name']==b['name']
    for src,dst in zip(a['samplers'],b['samplers'],strict=True):
        assert src['interpolation']==dst['interpolation']
        for k in ('input','output'):
            assert np.array_equal(glb.accessor(src[k]),old.accessor(dst[k]))
m=Model(glb)
times={name:round(m.clip_times(name)[-1],6) for name in m.clips}
assert times==dict(Standing=2.5,Walk2=1.,Walking=1.,Jog=.7,Hit=.875,Fidget=3.033333,Death=1.866667,Dead=1.)
assert doc['meshes'][0]['extras']==dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
levels=[]
for l in range(4):
    triangles=[]
    for i,pr in enumerate(doc['meshes'][l]['primitives']):
        ids=glb.accessor(pr['indices']).astype(int).reshape(-1,3)
        v=glb.accessor(pr['attributes']['POSITION'])
        src=np.load(s4/f'{list(parts)[i]}{l}_bake.npz') if l else None
        f=src['tri'] if l else T[group==i]
        st=src['uv'] if l else uv[group==i]
        assert np.allclose(v[ids]@axes.T*1000,V[f],rtol=0,atol=.0002)
        assert np.max(abs(glb.accessor(pr['attributes']['TEXCOORD_0'])[ids]-st))<1e-6
        j=glb.accessor(pr['attributes']['JOINTS_0']).astype(int)
        w=glb.accessor(pr['attributes']['WEIGHTS_0'])
        assert np.allclose(w.sum(1),1) and w.min()>=0 and w.shape[1]==4
        expected=rig['weights'][f.ravel()]
        assert np.allclose(np.take_along_axis(expected,j[ids.ravel()],axis=1),w[ids.ravel()],atol=1.e-6)
        for k in range(6):
            assert len(material(l,i,k)['extras']['openyamm_region_ramps'])==4
        triangles.append(f)
    tri=np.vstack(triangles)
    shadow=doc['meshes'][4+l]['primitives'][0]
    sid=glb.accessor(shadow['indices']).astype(int).reshape(-1,3)
    assert np.allclose(glb.accessor(shadow['attributes']['POSITION'])[sid]@axes.T*1000,V[tri],rtol=0,atol=.0002)
    assert sorted(k for x in shadow['extensions'][ext]['mappings'] for k in x['variants'])==list(range(6))
    edges=np.c_[tri.ravel(),np.roll(tri,1,1).ravel()]
    _,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert n.min()==n.max()==2 and len(np.unique(edges,axis=0))==len(edges)
    # Check that every edge along each sleeve mouth survived and the hem still forms a ring.
    rings=sections['bell'][3]
    mirror=dict(zip(sections['arm'],sections['mirror']))
    pairs={tuple(x) for x in edges}
    for ring in [rings,[mirror[i] for i in rings]]:
        assert all((a,b) in pairs for a,b in zip(ring,ring[1:]+ring[:1]))
    a,b,c=V[tri].transpose(1,0,2)
    # A horizontal cut just above the hem must give one closed outer circuit around the centre.
    skirt=np.isin(tri,T[np.isin(tags,['Skirt','Bodice','Hem','Underskirt'])]).all(1)
    seg=tri[skirt]
    start=seg.ravel()
    end=np.roll(seg,1,1).ravel()
    cut=(V[start,2]<160)!=(V[end,2]<160)
    ids,inv,counts=np.unique(np.sort(np.c_[start[cut],end[cut]],axis=1),axis=0,return_inverse=True,return_counts=True)
    assert counts.min()==counts.max()==2
    ij=inv.reshape(-1,2)
    rings,lab=csgraph.connected_components(coo_matrix((np.ones(len(ij)),ij.T),shape=(len(ids),len(ids))),directed=False)
    assert rings==2,rings
    levels.append(dict(triangles=len(tri),shadow=len(sid),paired_edges=len(edges)//2,cuff_edges_each=20,hem_rings=rings))
    print(l,levels[-1],flush=True)

gait=(r4/'gait.txt').read_text()
assert 'PASSED' in gait
walk,run=map(float,re.findall(r'measured ([0-9.]+) feet',gait))
rows=[]
worlds={}
for world,count in [('mm7',9),('xeen',1)]:
    path0=P.parents[2]/f'assets_dev/worlds/{world}/models/actors.yml'
    group_rows=[r for r in yaml.safe_load(path0.read_text())['actors'] if r.get('model')=='worlds/mm7/models/mm7_m372.glb']
    assert len(group_rows)==count
    for row in group_rows:
        assert row['skin'] in looks and row['scale']==102.9
        anim=row['animation']
        assert anim['upper_body_root']=='B_Spine' and anim['look']['nodes']==['B_Neck','B_Head']
        anim.update(stride_length=walk,run_stride_length=run)
        anim['look']['max_pitch_degrees']=20
        assert anim['look']['max_yaw_degrees']==60
    rows.extend(group_rows)
    worlds[world]=[dict(r,model=str(path)) for r in group_rows]
(out/'binding_proposal.yml').write_text('# Proposed only. First nine rows belong to MM7, last row to Xeen.\n'+yaml.safe_dump(dict(actors=rows),sort_keys=False))
(r4/'contract.json').write_text(json.dumps(dict(durations=times,levels=levels,sha256=hashlib.sha256(path.read_bytes()).hexdigest()),indent=2))
results=[]
for world,items in worlds.items():
    results.extend(audit(world,None,2.5,.01,actors=items))
    print(world,'floor',len(items),flush=True)
(r4/'floor.json').write_text(json.dumps(results,indent=2))
assert len(results)==10 and not any(i['problems'] for i in results)
