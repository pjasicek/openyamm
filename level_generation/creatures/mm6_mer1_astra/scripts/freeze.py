"""Record per-corner UVs in original triangle order. Shared atlas across club levels."""
import sys,bpy,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from glblib import Glb
import uv_atlas
bpy.ops.wm.read_factory_settings(use_empty=True)
head=['Face','Crop','Cap','LEye','REye','LBrow','RBrow']
raw,parts=json.loads((P/'work/mesh.json').read_text())
lod=np.load(P/'work/levels.npz')
for key in sys.argv[sys.argv.index('--')+1:]:
    path=P/f'work/frozen/{key}.npz'
    assert not path.exists(),path
    club=key=='Club'
    g=Glb(P/('export/mm6_mer1_club_astra.glb' if club else 'export/mm6_mer1.glb'))
    vs=[];fs=[];ls=[];ids=[];offset=0
    for level in (range(4) if club else [int(key[-1]) if key.startswith('Far') else 0]):
        pr=g.d['meshes'][level]['primitives'][0]
        v=g.acc(pr['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        f=g.acc(pr['indices']).reshape(-1,3).astype(int)
        if club:label=np.repeat('Club'+str(level),len(v))
        elif level:label=lod[f'body{level}region']
        else:label=np.concatenate([np.repeat(k,len(vv)) for k,vv,*_ in parts[:-1]])
        take=np.isin(label[f[:,0]],head)==(key=='Head') if key in ['Head','Body'] else np.ones(len(f),bool)
        ids.extend(np.flatnonzero(take))
        vs.extend(v);fs.extend(f[take]+offset);ls.extend(label[f[take,0]]);offset+=len(v)
    lab=np.array(ls)
    u,ix=np.unique(fs,return_inverse=True)
    F=ix.reshape(-1,3);V=np.array(vs)[u]
    if club:
        # Split the long handle into three sections so each can rotate inside a square.
        section=np.digitize(V[F,2].mean(1),[.11,.296])
        pairs,ix=np.unique(np.c_[F.ravel(),np.repeat(section,3)],axis=0,return_inverse=True)
        V=V[pairs[:,0]];u=u[pairs[:,0]];F=ix.reshape(-1,3)
    mesh=bpy.data.meshes.new(key);mesh.from_pydata(V.tolist(),[],F.tolist())
    ob=bpy.data.objects.new(key,mesh);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    factors={}
    for l in np.unique(lab):
        group=ob.vertex_groups.new(name=l)
        group.add(np.unique(F[lab==l]).tolist(),1.,'REPLACE')
        factors[l]=({'Club0':1.,'Club1':.86,'Club2':.72,'Club3':.50}.get(l,1.) if club else
                    1.65 if l=='Face' else 1.55 if 'Palm' in l or 'Eye' in l else .79 if l in ['Cap','Crop','Belt'] else 1.)
    size=dict(Head=1024,Body=2048,Club=512,Far1=1024,Far2=768,Far3=512)[key]
    rep=uv_atlas.unwrap(ob,size=size,margin_px=3 if key=='Body' else 2 if size>=1024 else 1,
        group_factors=factors,cut_closed=True,weld=0,sparrow_runs=1,sparrow_seconds=29,sparrow_fill=.683)
    print(key,rep['use'],rep['charts'],rep['fallbacks'],flush=True)
    (P/f'review/stopB/uv_{key}.json').write_text(json.dumps(rep,default=str,indent=2))
    assert not rep['fallbacks']
    assert np.array_equal(F,np.array([p.vertices[:] for p in mesh.polygons]))
    uv=np.empty(len(mesh.loops)*2,np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,3,2)
    uv[:,:,1]=1-uv[:,:,1]
    assert np.isfinite(uv).all()
    np.savez(path,v=V,f=F,uv=uv,lab=lab,ids=ids,size=size,original=u)
    bpy.data.objects.remove(ob,do_unlink=True)
