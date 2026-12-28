"""Only the four skin maps with derived normals and the C ramps can change after B2."""
from bake import samples
from parts import A,P,Glb
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter,binary_erosion
from hashlib import sha256
import numpy as np
import textured
import yaml

def sha(path):
    return sha256(path.read_bytes()).hexdigest()

def verify():
    ready=P/'ready'
    old=P/'work/beforeB3'
    source=P/'work/cand/source/worlds/mm6/models'
    for folder in (old,ready):
        for line in (folder/'sha256.txt').read_text().splitlines():
            check,name=line.split()
            assert sha(folder/name)==check
            if folder==ready and name.endswith('.glb'):
                assert sha(source/name)==check
            print(folder.name,name,check)
    for name in ['mm6_mer1_club_astra.glb','actors_rows.patch']:
        assert (old/name).read_bytes()==(ready/name).read_bytes()
    print('Club and proposed rows identical. Both private cook sources match ready.')
    a,b=[Glb(folder/'mm6_mer1.glb') for folder in (old,ready)]
    a.j,b.j=a.d,b.d
    skip={'buffers','bufferViews','materials'}
    for k in (a.d.keys()|b.d.keys())-skip:
        assert a.d[k]==b.d[k],k
    for i in range(len(b.d['accessors'])):
        assert a.acc(i).tobytes()==b.acc(i).tobytes(),i
    print(len(b.d['accessors']),'identical accessors including indices, positions, normals, UVs, joints, weights and binds.')
    print(len(b.d['animations']),'identical clips with',sum(len(x['channels']) for x in b.d['animations']),'channels.')
    count=0
    for before,after in zip(a.d['materials'],b.d['materials'],strict=True):
        if before==after:continue
        assert after['name'].endswith('_mer1_c')
        x,y=[m['extras']['openyamm_region_ramps'][0] for m in (before,after)]
        rgb=np.array(y['colors'])
        assert rgb.shape==(16,3) and np.all(rgb[:,0]>0) and np.all(rgb[:,1:]==0)
        x['colors']=y['colors']
        assert before==after
        print(after['name'],'changed only the red wool ramp, 16 fully saturated stops.')
        count+=1
    assert count==4
    def buf(g,i):
        v=g.d['bufferViews'][i]
        return g.B[v['byteOffset']:v['byteOffset']+v['byteLength']]
    images={im['bufferView']:i for i,im in enumerate(a.d['images'])}
    changed=set()
    assert len(a.d['bufferViews'])==len(b.d['bufferViews'])
    for i in range(len(b.d['bufferViews'])):
        if buf(a,i)==buf(b,i):continue
        j=images[i]
        name=b.d['images'][j]['name']
        key,kind=name.split('_')
        assert b.d['textures'][j]['source']==j
        assert key in ('Head','Far1','Far2','Far3') and kind in ('basecolor','normal')
        delta=np.any(textured.image(a,j)!=textured.image(b,j),axis=2)
        q=np.load(P/f'work/frozen/{key}.npz')
        take,idx,_=samples(q)
        cls=np.asarray(Image.open(P/f'work/maps/{key}_material_classes.png'))
        assert np.array_equal(take,np.flatnonzero(cls))
        allowed=np.zeros(cls.size,bool)
        allowed[take]=np.isin(q['lab'][idx],['Face','Crop'])&(cls.ravel()[take]==1)
        nearest=distance_transform_edt(cls==0,return_distances=False,return_indices=True)
        allowed=allowed.reshape(cls.shape)[tuple(nearest)]
        assert delta.any() and not np.any(delta&~allowed)
        if kind=='basecolor':
            # Avoid the atlas boundary in the grain comparison.
            interior=binary_erosion(allowed&(cls==1),iterations=4)
            for obj in (a,b):
                rgb=textured.image(obj,j)
                y=rgb@[.299,.587,.114]
                detail=np.std((y-gaussian_filter(y,3))[interior])
                med=np.median(rgb[interior],axis=0)
                print(key,obj.path.parent.name,'skin RGB',med,'whole skin residual SD',round(detail,2))
        changed.add(name)
        print(name,np.count_nonzero(delta&(cls!=0)),'skin texels changed,',np.count_nonzero(delta&(cls==0)),
              'padding, zero outside skin and its padding.')
    assert len(changed)==8
    print(len(images)-len(changed),'identical PNGs including all ORM and wool masks and the entire Body atlas.')
    assert 'RESULT no FAIL' in (A/'glb.txt').read_text()
    for run in ['faces','day','tomb','lip']:
        folder=A/'game'/run
        pics=list(folder.glob('*.png'))
        assert len(pics)==3 and min(p.stat().st_mtime for p in pics)>=(ready/'mm6_mer1.glb').stat().st_mtime
        log=(folder/'game.log').read_text(errors='replace')
        assert 'model_shadow_quality=3' in log
        if run=='lip':
            assert ' lod=2 ' in log
        else:
            load=lambda p:yaml.safe_load(p.read_text())['shots']
            assert load(folder/'tour.yml')==load(P/'review/stopB2/game'/run/'tour.yml')
        print(run,len(pics),'new pictures,','B2 camera match' if run!='lip' else 'forced LOD2')
    from boards import board
    pairs=[(stage+'  /  '+caption,Image.open(A/f'{prefix}{key}.png')) for stage,prefix in [('B2','B2_'),('B3','')]
           for key,caption in [('both','two-sided preview'),('single','single-sided GLB')]]
    board('mouth','LOD2 mouth, same geometry and normals in all four views',pairs,2)
    print('PASS')

if __name__=='__main__':verify()
