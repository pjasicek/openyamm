"""Prove the only edits are to designated texture regions and ramps, before and after the desktop cook."""
import hashlib,io,json
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from meter5 import P,root,relative,asset,read,w,out,draw,LUMA
from texels import sample
from regions import parts,work
from inputs import Glb

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def compare(a,b):
    for k in ('nodes','scenes','skins','animations','meshes','textures','accessors','extensions'):
        assert a.json[k]==b.json[k],k
    def raw(g,i):
        v=g.json['bufferViews'][i]
        j=v.get('byteOffset',0)
        return g.bin[j:j+v['byteLength']]
    # Compare raw bytes. This includes every sampler input/output and inverse bind matrix.
    ids={x['bufferView'] for x in a.json['accessors']}
    assert all(raw(a,i)==raw(b,i) for i in ids)
    counts={}
    for mesh in b.json['meshes']:
        def size(key):
            return sum(b.json['accessors'][p[key] if key=='indices' else p['attributes'][key]]['count']
                       for p in mesh['primitives'])
        counts[mesh['name']]={k:size(k) for k in ['indices',*mesh['primitives'][0]['attributes']]}
    for left,right in zip(a.json['materials'],b.json['materials'],strict=True):
        for m in (left,right):
            m.get('extras',{}).pop('openyamm_region_ramps',None)
        assert left==right
    return dict(accessors=len(b.json['accessors']),bytes=sum(len(raw(a,i)) for i in ids),changed=0,
                nodes=len(b.json['nodes']),samplers=sum(len(k['samplers']) for k in b.json['animations']),meshes=counts)

def protected():
    result={}
    for level in [0,2,3]:
        for part in ['body','head']:
            def colour(run):
                g=asset(run)
                mat=g.json['materials'][g.json['meshes'][level]['primitives'][int(part=='head')]['material']]
                t=mat['pbrMetallicRoughness']['baseColorTexture']['index']
                v=g.json['bufferViews'][g.json['images'][g.json['textures'][t]['source']]['bufferView']]
                i=v.get('byteOffset',0)
                return np.array(Image.open(io.BytesIO(g.bin[i:i+v['byteLength']])))
            orig=colour('base')
            if level==0:
                f,_,valid=sample(part,len(orig))
                labels=parts[np.load(work/f'{part}_uv.npz')['which']][f].copy()
                labels[~valid]=''
            else:labels=np.load(P/f'work/s4/{part}{level}_labels.npy')
            mask=np.isin(labels,['Boot','Sole','Cuff','Rope','Beard','Hair','Brow','Lash','Eye','Iris','Limbus','Pupil'])
            assert np.array_equal(orig[mask],colour('test')[mask])
            result[part+str(level)]=int(mask.sum())
    return result

def folds():
    rgb=read('test','basecolor')
    f,_,valid=sample('body',len(rgb))
    tags=parts[np.load(work/'body_uv.npz')['which']][f]
    masks=read('test','region_mask')
    assert np.array_equal(masks.sum(2),read('base','region_mask').sum(2))
    assert np.all(masks[:,:,2:]==0)
    # A normalized low pass separates the drape from the added 3–8 mm nap.
    result={}
    for name in ['Mantle','Lining','Collar','Hem','Pouch','Trousers']:
        keep=valid&(tags==name)
        reduced=gaussian_filter(keep.astype('f'),8)[keep]
        result[name]={}
        plane=np.zeros_like(f,'f')
        for tier in 'ABCD':
            sample_mask=np.zeros((keep.sum(),2))
            sample_mask[:,int(name=='Trousers')]=255
            plane[keep]=draw('test',tier,rgb[keep],sample_mask)@LUMA
            y=gaussian_filter(plane,8)[keep]/reduced
            ratios=np.array([y.min(),y.max()])/np.median(y)
            assert ratios[0]>=.70 and ratios[1]<=1.20,(tier,name,ratios)
            result[name][tier]=ratios.round(6).tolist()
    return result

if __name__=='__main__':
    old=w/'base'/relative
    new=P/'export/mm6_pmn2_astra.glb'
    staff=P/'export/mm6_pmn2_staff_astra.glb'
    assert digest(old)==digest(root/'assets_source'/relative)
    assert digest(new)==digest(w/'test'/relative)
    assert digest(staff)==digest(root/'assets_source/worlds/mm6/models/mm6_pmn2_staff.glb')
    assert digest(w/'before'/relative)==digest(root/'assets_dev'/relative)
    source=compare(Glb(old),Glb(new))
    a,b=Glb(root/'assets_dev'/relative),Glb(w/'cooked'/relative)
    cooked=compare(a,b)
    assert a.bin==b.bin
    result=dict(files={f.name:digest(f) for f in (old,new,staff)},source=source,cooked=cooked,
                cooked_binary_bytes=len(b.bin),unchanged_texels=protected(),folds=folds())
    print(source,cooked,flush=True)
    (out/'parity.json').write_text(json.dumps(result,indent=2))
