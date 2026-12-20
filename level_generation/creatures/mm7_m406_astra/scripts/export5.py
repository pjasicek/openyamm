"""Subset the frozen GLB attributes by source corner and rebuild the welded LOD0 shadow."""
from runtime4 import *
from glb_pose import COMPONENTS
from export4b import payload,read_glb,write_glb,digest
from ladder5 import cuts
import shutil
D=W/'s5'
out=P/'review/s5'
source=W/'s4c/reviewed.glb'
def export(tag):
    a=np.load(D/f'mesh_{tag}.npz')
    sel=a['sel']
    g=Glb(source)
    doc,old=read_glb(source)
    views={}
    def change(n,val):
        acc=doc['accessors'][n]
        k=acc['bufferView']
        assert not acc.get('normalized') and not acc.get('byteOffset') and k not in views
        val=np.asarray(val,COMPONENTS[acc['componentType']])
        assert g.accessor(n).size*val.itemsize==doc['bufferViews'][k]['byteLength']
        acc['count']=len(val)
        for key,fn in [('min',np.min),('max',np.max)]:
            if key in acc:acc[key]=fn(val.reshape(len(val),-1),axis=0).tolist()
        views[k]=val.tobytes()
    for i,prim in enumerate(doc['meshes'][0]['primitives']):
        ids=np.full_like(t,-1)
        ids[head==i]=g.accessor(prim['indices']).reshape(-1,3)
        choice=head[sel]==i
        corners=ids.ravel()[a['corners'][choice]]
        assert corners.min()>=0
        used,indices=np.unique(corners,return_inverse=True)
        for key,n in prim['attributes'].items():
            values=g.accessor(n)
            if key=='POSITION':
                assert np.max(abs(values[corners]@C.T-a['verts'][a['faces'][choice]]))<1e-6
            change(n,values[used])
        change(prim['indices'],indices.ravel())
    prim,=doc['meshes'][4]['primitives']
    src=a['src_index']
    f=a['faces']
    normal=np.zeros((len(src),3))
    fn=geometry(v[src[f]])[1]@C
    for j in range(3):np.add.at(normal,f[:,j],fn)
    assert np.linalg.norm(normal,axis=1).min()>1e-6
    for key,n in prim['attributes'].items():
        value=g.accessor(n)[src]
        if key=='POSITION':assert np.max(abs(value@C.T-a['verts']))<1e-6
        change(n,unit(normal) if key=='NORMAL' else value)
    change(prim['indices'],f.ravel())
    data=bytearray()
    for i,view in enumerate(doc['bufferViews']):
        buf=views.get(i,payload(old,view))
        data.extend(bytes(-len(data)%4))
        view.update(byteOffset=len(data),byteLength=len(buf))
        data.extend(buf)
    path=D/f'{tag}.glb'
    write_glb(path,doc,data)
    result,binary=read_glb(path)
    for i,(before,after) in enumerate(zip(g.json['bufferViews'],result['bufferViews'])):
        assert payload(binary,after)==views.get(i,payload(old,before))
    assert not set(views).intersection(im['bufferView'] for im in result['images'])
    assert {k:x for k,x in g.json.items() if k not in ('buffers','bufferViews','accessors')}=={
            k:x for k,x in result.items() if k not in ('buffers','bufferViews','accessors')}
    g=Glb(path)
    counts=[]
    for mesh in result['meshes']:
        count=0
        for pr in mesh['primitives']:
            assert [r['variants'] for r in pr['extensions'][ext]['mappings']]==[[0],[1],[2]]
            assert np.allclose(g.accessor(pr['attributes']['WEIGHTS_0']).sum(1),1)
            assert g.accessor(pr['indices']).max()<len(g.accessor(pr['attributes']['POSITION']))
            count+=g.accessor(pr['indices']).size//3
        counts.append(count)
    assert counts==[len(f),4998,2020,1202]*2
    print(tag,counts,flush=True)
    return dict(sha256=digest(path),triangles=counts,images_unchanged=len(result['images']),
                updated_views=len(views),identical_views=len(result['bufferViews'])-len(views))

def choose(tag):
    manifest=json.loads((out/'export.json').read_text())
    path=D/f'{tag}.glb'
    assert json.loads((out/'selection.json').read_text())['picked']==tag
    assert not json.loads((out/f'drift_{tag}.json').read_text())['large']
    assert not any(row['escaping'] for row in json.loads((out/f'uv_{tag}.json').read_text())['nodes']['M406'][0])
    assert digest(path)==manifest[tag]['sha256']
    rows=yaml.safe_load((P/'review/s4/actors.yml').read_text())['actors']
    for row in rows:
        row['model']=str(path)
        prop,=row['attachments']
        assert prop['node']=='Sword'
        prop['model']=str(W/'before_install/mm7_m406_sword.glb')
    results=audit('mm7',None,2.5,.01,actors=rows)
    (out/'floor.json').write_text(json.dumps(results,indent=2))
    assert results and not any(r['problems'] for r in results)
    shutil.copyfile(path,output)
    (D/'picked.txt').write_text(tag+'\n')
    (out/'receipt.json').write_text(json.dumps(dict(manifest[tag],source=digest(source),pick=tag),indent=2))
if __name__=='__main__':
    if len(sys.argv)>1:choose(sys.argv[1])
    else:(out/'export.json').write_text(json.dumps({tag:export(tag) for tag in cuts},indent=2))
