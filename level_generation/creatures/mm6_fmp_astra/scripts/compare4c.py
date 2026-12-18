"""Compare the released primitives and animation streams with the pre-revision binary."""
import hashlib,sys
from scipy.spatial import cKDTree
from PIL import Image
from inputs import Glb
from jaw import *
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
original=src/'mm6_fmp_astra.glb'
target=P/'export/mm6_fmp_astra.glb'
assert digest(original)=='52a3c665d1b5ec3f2c647b3388e78a9e1ccc773cae36a02d4e72c69ee1f4f241'
def same(a,b):
    assert a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes(),(a.shape,b.shape)
def audit(left,right):
    a,b=Glb(left),Glb(right)
    def items(group):
        x,y=a.json[group],b.json[group]
        assert len(x)==len(y)
        return zip(x,y)
    for n,m in items('nodes'):assert n==m
    for n,m in items('materials'):assert n['name']==m['name']
    for n,m in items('skins'):
        assert n['joints']==m['joints']
        same(a.accessor(n['inverseBindMatrices']),b.accessor(m['inverseBindMatrices']))
    def identical(i,j):
        def stream(g,i):
            acc=g.json['accessors'][i]
            v=g.json['bufferViews'][acc['bufferView']]
            assert not acc.get('byteOffset') and not v.get('byteStride')
            start=v.get('byteOffset',0)
            return (acc['componentType'],acc['count'],acc['type'],g.bin[start:start+v['byteLength']])
        assert stream(a,i)==stream(b,j),(i,j)
    reports={}
    for n,m in items('animations'):
        assert n['name']==m['name'] and n['channels']==m['channels']
        assert len(n['samplers'])==len(m['samplers'])
        for r,s in zip(n['samplers'],m['samplers']):
            assert r.get('interpolation')==s.get('interpolation')
            for k in ['input','output']:identical(r[k],s[k])
        reports[n['name']]=len(n['samplers'])
    bind=np.load(w/'bound.npz')
    q=bind['v'][:,[0,2,1]]*[1,1,-1]
    tree=cKDTree(data['v'][:,[0,2,1]]*[1,1,-1])
    moved=np.where(np.any(data['v']!=bind['v'],1))[0]
    for k in ('tri','W','loops','tag','sharp','head'):same(data[k],bind[k])
    assert set(tags[np.isin(T,moved).any(1)])<=set(['Face','Neck'])
    result=dict(before=digest(left),after=digest(right),animation_samplers=reports,moved=len(moved),primitives=[])
    for r,s in zip(a.json['meshes'][0]['primitives'],b.json['meshes'][0]['primitives']):
        identical(r['indices'],s['indices'])
        aa,bb=r['attributes'],s['attributes']
        assert set(aa)==set(bb)
        for k in ('TEXCOORD_0','WEIGHTS_0','JOINTS_0'):identical(aa[k],bb[k])
        pa,pb=a.accessor(aa['POSITION']),b.accessor(bb['POSITION'])
        d,j=tree.query(pa)
        assert d.max()<1.e-6 and np.max(abs(pb-q[j]))<1.e-6
        fixed=~np.isin(j,moved)
        same(pa[fixed],pb[fixed])
        na,nb=a.accessor(aa['NORMAL']),b.accessor(bb['NORMAL'])
        outside=~np.isin(j,np.unique(tissue))
        print('Normals outside',outside.sum(),np.max(abs(na[outside]-nb[outside])))
        same(na[outside],nb[outside])
        result['primitives'].append(dict(vertices=len(j),fixed=int(fixed.sum()),attributes=sorted(aa),indices=a.accessor(r['indices']).size))
    return result
def borders():
    from texels import neck_distance
    from scipy.ndimage import map_coordinates
    g=Glb(target)
    result={}
    for level,mi in enumerate([0]+g.json['meshes'][0]['extras']['openyamm_lods']):
        means=[]
        for i,p in enumerate(g.json['meshes'][mi]['primitives']):
            index=g.accessor(p['indices']).ravel().astype(int).reshape(-1,3)
            v=g.accessor(p['attributes']['POSITION'])[:,[0,2,1]]*[1000,-1000,1000]
            # Sample every edge in both UV charts, including the corner duplicates at chart cuts.
            on_ring=neck_distance(v)<.05
            edges=np.stack((index,np.roll(index,1,1)),axis=2).reshape(-1,2)
            line=edges[on_ring[edges].all(1)]
            assert len(line)==32
            s,t=g.accessor(p['attributes']['TEXCOORD_0'])[line].transpose(1,0,2)
            uv=np.linspace(s,t,64,endpoint=False).reshape(-1,2)
            if level<2:
                stem=P/'textures'/('fmp_head' if i else 'fmp')
            else:stem=w/'locked/balanced'/f'lod{level}_p{i}'
            def read(suffix):
                arr=np.array(Image.open(str(stem)+suffix))
                return np.stack([map_coordinates(c,(uv[:,::-1]*arr.shape[:2]-.5).T,order=1,mode='nearest')
                                 for c in arr.transpose(2,0,1)],1)
            # The far PNGs have opaque alpha. Only red drives a ramp.
            assert not read('_region_mask.png' if level<2 else '_mask.png')[:,0].any()
            means.append(read('_basecolor.png')[:,:3].mean(0))
        result[level]=abs(means[0]-means[1]).tolist()
        print('Neck',level,result[level])
    return result
if __name__=='__main__':
    if 'base' in sys.argv:
        print(audit(src/'lod0.glb',w/'lod0.glb'))
        sys.exit()
    proof=audit(original,target)
    for key in ['fmp','fmp_head']:
        mask=key+'_region_mask.png'
        assert (P/'textures'/mask).read_bytes()==(src/'textures'/mask).read_bytes()
    atlas=np.load(w/'head_1024_samples.npz')
    labels=np.load(w/'head_uv.npz')['tags'][atlas['face']]
    x,y,z=atlas['xyz'].transpose(2,0,1)
    def img(tex):return np.array(Image.open(P/'textures'/('fmp_head_'+tex+'.png'))).astype(float)
    base=img('basecolor')
    old=np.array(Image.open(src/'textures/fmp_head_basecolor.png')).astype(float)
    orm=img('orm')
    L=np.array([.2126,.7152,.0722])
    norm=img('normal')[:,:,:3]/127.5-1
    proof['jaw']=[]
    for h in range(1410,1440,5):
        zone=(abs(x)<48)&(y<-48)&(z>=h)&(z<h+5)&np.isin(labels,['Face','Neck'])&atlas['inside']
        same(old[zone],base[zone])
        lum=base[zone,:3]@L
        tilt=np.rad2deg(np.arccos(unit(norm[zone])[:,2].clip(-1,1)))
        proof['jaw'].append(dict(z=h,luma=[lum.min(),np.percentile(lum,1),lum.mean()],orm=orm[zone].mean(0).tolist(),normal_p99=np.percentile(tilt,99)))
    white=(labels=='Eye')&atlas['inside']
    proof['white_luma']=[float((v[white,:3]@L).mean()) for v in [old,base]]
    proof['neck_delta']=json.loads((out/'dye.json').read_text())['difference']
    proof['neck_ring_rgb_difference']=borders()
    assert np.max(list(proof['neck_ring_rgb_difference'].values()))<3
    print(proof['after'])
    (out/'identity.json').write_text(json.dumps(proof,indent=2))
