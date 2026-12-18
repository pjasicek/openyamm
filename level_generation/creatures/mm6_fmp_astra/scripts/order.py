"""Restore S4 head attribute splits after Blender merges equivalent corner normals."""
from compare4c import *
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb,write_glb,_compact

base=Glb(src/'lod0.glb')
pr=base.json['meshes'][0]['primitives'][1]
def corners(g,p):return g.accessor(p['indices']).ravel().astype(int)
def raw(g,i):
    a=g.json['accessors'][i]
    b=g.json['bufferViews'][a['bufferView']]
    assert not a.get('byteOffset') and not b.get('byteStride')
    s=b.get('byteOffset',0)
    return g.bin[s:s+b['byteLength']]
def align(path):
    g=Glb(path)
    doc,buf=read_glb(path)
    buf=bytearray(buf)
    dst=doc['meshes'][0]['primitives'][1]
    old,new=corners(base,pr),corners(g,dst)
    ids,first=np.unique(old,return_index=True)
    assert np.array_equal(ids,np.arange(len(ids)))
    def put(i,b):
        acc=doc['accessors'][i]
        buf.extend(bytes(-len(buf)%4))
        v=doc['bufferViews'][acc['bufferView']]
        v.update(byteOffset=len(buf),byteLength=len(b))
        buf.extend(b)
    for k,i in dst['attributes'].items():
        j=pr['attributes'][k]
        x=base.accessor(j)
        y=g.accessor(i)[new]
        if k=='POSITION':
            result=y[first]
            same(result[old],y)
            encoded=result.tobytes()
        elif k=='NORMAL':
            # A change in the local basis can re-quantise untouched custom normals.
            v=base.accessor(pr['attributes']['POSITION'])
            d,a=cKDTree(data['v'][:,[0,2,1]]*[1,1,-1]).query(v)
            assert d.max()<1.e-6
            result=x.copy()
            changed=np.any(data['normals']!=np.load(w/'bound.npz')['normals'],axis=-1)
            mask=np.isin(a,T[changed])
            result[mask]=y[first][mask]
            drift=np.max(np.linalg.norm(result[old]-y,axis=1))
            print(path.name,'max corner normal delta',drift)
            assert drift<.003
            encoded=result.tobytes()
        else:
            same(x[old],y)
            encoded=raw(base,j)
        acc=doc['accessors'][i]
        assert acc['componentType']==base.json['accessors'][j]['componentType']
        acc['count']=len(x)
        put(i,encoded)
    put(dst['indices'],raw(base,pr['indices']))
    doc,packed=_compact(doc,buf)
    write_glb(path,doc,packed)
for item in sys.argv[1:]:
    assert item in ['lod0','near','reduced']
    align(w/(item+'.glb'))
