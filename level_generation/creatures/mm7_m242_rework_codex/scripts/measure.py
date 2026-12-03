"""Measure identical poses and all eight skinned meshes, including far-LOD cape edges and fractured claws."""
from common import *
from hands import components
from scipy.spatial.transform import Rotation as R
import hashlib,yaml
import floor_audit,gait_audit

def series(path):
    g=Glb(path);m=Model(g);names=[n['name'] for n in g.json['nodes']]; jn=np.array(names)[m.joints]
    meta=[]
    for mesh in g.json['meshes']:
        p=mesh['primitives'][0];a=p['attributes'];pos=g.accessor(a['POSITION']);tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
        ids=g.accessor(a['JOINTS_0']).astype(int); wt=g.accessor(a['WEIGHTS_0']);wt/=wt.sum(1,keepdims=True)
        nm=jn[ids[np.arange(len(pos)),wt.argmax(1)]]
        e=np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1)
        e=np.unique(e,axis=0);length=np.linalg.norm(pos[e[:,1]]-pos[e[:,0]],axis=1)
        sel=length>.0005;e=e[sel];length=length[sel]
        label=components(pos,tri)
        # Identify the cape shell by its hood and skirt plus both shoulders; the skull is a different component.
        hood_ids=[idx for idx in np.unique(label) if pos[label==idx,1].max()>1.72 and pos[label==idx,1].min()<1.25]
        hood=np.isin(label[e[:,0]],hood_ids)&(pos[e,1].min(1)>1.40)
        claw=np.array([('Hand' in n or 'Finger' in n) for n in nm])
        claw_edge=claw[e].all(1)
        meta.append((mesh['name'],np.c_[pos,np.ones(len(pos))],wt,ids,e,length,hood,claw_edge))
    result={}
    for role in m.clips:
        ts=np.linspace(0,m.clip_times(role)[-1],round(m.clip_times(role)[-1]*48)+1)
        world=np.stack([m.world(m.sample(role,float(t))) for t in ts]);pals=world[:,m.joints]@m.inverse_binds
        data={}
        for name,pos,wt,ids,edges,length,hood,claw in meta:
            mins=[];maxs=[];hood_max=[];hood99=[];clawmax=[];stretch=[]
            for pal in pals:
                xyz=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),pos)[:,:3]
                ratio=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/length
                mins.append(xyz[:,1].min());maxs.append(xyz[:,1].max())
                if np.any(hood):
                    hood_max.append(ratio[hood].max());hood99.append(np.percentile(ratio[hood],99))
                clawmax.append(ratio[claw].max() if np.any(claw) else 0);stretch.append(ratio.max())
            data[name]=dict(floor_min_m=min(mins),top_max_m=max(maxs),height_end_m=maxs[-1]-mins[-1],
                 hood_max=max(hood_max,default=None),hood_p99=max(hood99,default=None),edge_max=max(stretch),claw_max=max(clawmax))
        pose=world[:,names.index('B_Pelvis'),:3,3]
        digits=[i for i,n in enumerate(names) if 'Finger' in n]
        def angles(i):
            q=world[:,m.parent[i],:3,:3].transpose(0,2,1)@world[:,i,:3,:3]
            return np.degrees(R.from_matrix(q[0].T@q).magnitude()).max()
        data['pelvis_y_m']=[pose[:,1].min(),pose[:,1].max()]
        data['finger_excursion_deg']={names[i]:angles(i) for i in digits}
        result[role]=data
    return result

def contracts():
    a,b=Glb(OLD),Glb(OUT); hashes={}
    for attr in ['materials','textures','images','extensions']:
        if attr!='images':assert a.json[attr]==b.json[attr],attr
    for g,name in [(a,'before'),(b,'candidate')]:
        hashes[name]=[]
        for img in g.json['images']:
            v=g.json['bufferViews'][img['bufferView']];o=v.get('byteOffset',0)
            hashes[name].append(hashlib.sha256(g.bin[o:o+v['byteLength']]).hexdigest())
    assert hashes['before']==hashes['candidate']
    # Compare against a separately replayed, free-hem-only depth adjustment on the source mesh.
    import cloth_fit
    cloth_fit.apply(a)
    cloth_fit.weights(a)
    import sleeve
    sleeve.apply(a,record=False)
    for mesh_a,mesh_b in zip(a.json['meshes'],b.json['meshes'],strict=True):
        assert mesh_a['name']==mesh_b['name'] and mesh_a.get('extras')==mesh_b.get('extras')
        for pa,pb in zip(mesh_a['primitives'],mesh_b['primitives'],strict=True):
            for k in ['material','extensions']:assert pa.get(k)==pb.get(k)
            if mesh_a['name'] in ('M242','M242_Shadow'):
                assert np.array_equal(a.accessor(pa['indices']),b.accessor(pb['indices']))
                for k in ['POSITION','NORMAL','TEXCOORD_0']:assert np.array_equal(a.accessor(pa['attributes'][k]),b.accessor(pb['attributes'][k]))
    # Round 1 changes only the six distant primitives. Compare the sampled animation channels
    # and rendered rigid digits against the hashed pilot, independent of accessor repacking.
    rollback=Glb(P/'work/before_review1/mm7_m242.glb')
    assert rollback.json['nodes']==b.json['nodes']
    def equal_accessor(i,j):
        assert np.array_equal(rollback.accessor(i),b.accessor(j))
    for sa,sb in zip(rollback.json['skins'],b.json['skins'],strict=True):
        assert sa['joints']==sb['joints']
        equal_accessor(sa['inverseBindMatrices'],sb['inverseBindMatrices'])
    for aa,ab in zip(rollback.json['animations'],b.json['animations'],strict=True):
        assert aa['name']==ab['name'] and aa['channels']==ab['channels']
        for left,right in zip(aa['samplers'],ab['samplers'],strict=True):
            assert left.get('interpolation')==right.get('interpolation')
            for k in ('input','output'):equal_accessor(left[k],right[k])
    rig=Model(b)
    names=np.array([b.json['nodes'][i]['name'] for i in rig.joints])
    from far_geometry import read
    for i,(ma,mb) in enumerate(zip(rollback.json['meshes'],b.json['meshes'],strict=True)):
        pr,src,fs=read(rollback,ma);other,dst,fd=read(b,mb)
        if i%4==0:
            equal_accessor(pr['indices'],other['indices'])
            for k in src:equal_accessor(pr['attributes'][k],other['attributes'][k])
            continue
        def digits(attrs,faces):
            ids=attrs['JOINTS_0'].astype(int)
            dom=names[ids[np.arange(len(ids)),attrs['WEIGHTS_0'].argmax(1)]]
            selected=faces[np.char.find(dom,'Finger')[faces].min(1)>=0]
            assert len(np.unique(dom[selected]))==30
            return sorted(row.tobytes() for row in np.concatenate([attrs[k][selected].reshape(len(selected),-1)
                for k in sorted(attrs)],axis=1))
        assert digits(src,fs)==digits(dst,fd),ma['name']
    assert hashlib.sha256(OUT.read_bytes()).hexdigest()==json.loads((MET/'review1-lods.json').read_text())['output']
    save('preservation.json',dict(meshes=[m['name'] for m in b.json['meshes']],images=hashes['candidate'],
        lod0_geometry_and_paint='original topology, normals and UVs; free hem and side sleeve rest positions as recorded in robe-bind-fit.json and sleeve-fit.json',far='reduced shroud and distant carpals; all 30 distal segments retain their exact pilot triangles, skinning, normals and UVs; all animation samples, native atlases, materials and ramp mappings preserved',sha256=hashlib.sha256(OUT.read_bytes()).hexdigest()))
    base=C/'audit_mm678_20261111/now_20261202'
    ref=json.loads((base/'scores.json').read_text())['mm9_attack_reference']['other']
    summ={}
    for name,file in [('before',base/'motion/mm7_m242.json'),('candidate',MET/'mm7_m242.json')]:
        d=json.loads(file.read_text())['clips'];s=d['Standing']['deform']
        summ[name]=dict(attack_ratio=sum(d['Attack'][k]/ref[k] for k in ('amp_p90','body_share','peak_speed'))/3,
             excess={n:max((round(v['bad_pct']-s[k]['bad_pct'],1),k) for k,v in c['deform'].items()) for n,c in d.items()},
             hands={n:v['hand_inside_pct'] for n,v in d.items()},loop={k:d[k]['loop_pop'] for k in ['Standing','Walking']})
    save('comparison.json',summ);print(json.dumps(summ))
if __name__=='__main__':
    if sys.argv[1]=='all':
        for name,file in [('before',OLD),('candidate',OUT)]:
            if name=='before' and (MET/'detail-before.json').exists():continue
            save('detail-'+name+'.json',series(file))
    elif sys.argv[1]=='bindings':
        for key,file in [('before',OLD),('candidate',OUT)]:
            rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
            for row in rows:row['model']=str(file)
            save(key+'-floor.json',floor_audit.audit('mm7','Ghost *',2.5,.01,rows))
            save(key+'-gait.json',gait_audit.audit('mm7','Ghost *',rows))
    else:contracts()
