"""Identify dyeable cloth by construction, independently of colour and lighting."""
from inputs import *
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
from gutter_fill import pad
from native_shading import transfer_ramps
tex=P/'textures'
review=P/'review/s3a'
data=np.load(work/'bound.npz')
tri=data['tri']
parts=data['tag'].astype('U12')
lo,hi=tri.min(1),tri.max(1)
parts[(parts=='Lining')&(hi>3100)]='Skirt'
parts[(parts=='Binding')&(hi<3100)]='Hem'
parts[(parts=='Binding')&(hi<3540)]='Skirt'
parts[(parts=='Binding')&(lo>=4770)]='Cuff'
# The short neck of each pouch turns into cloth above the ochre cinch.
parts[(parts=='Binding')&((hi<4545)|((lo>=4669)&(hi<4686)))]='Pouch'
parts[parts=='Binding']='Rope'
cloth=np.isin(parts,['Collar','Lining','Mantle','Hem','Trousers','Pouch'])
assert (parts=='Hem').sum()==96
assert not np.any(cloth[data['head']])
assert np.all(cloth[np.isin(data['tag'],['Collar','Pouch','Mantle','Trousers'])])
assert not np.any(cloth[np.isin(data['tag'],['Welt','Skirt','Rope','Jerkin','Arm','Neck','Hand','Boot'])])
tan=(167,114,80)
colours=dict(Face=tan,Neck=tan,Arm=tan,Hand=tan,Ear=tan,Nail=(181,126,97),Lip=(133,75,61),
    Brow=(61,40,31),Beard=(69,46,34),Hair=(64,43,33),Pupil=(17,12,10),Lash=(50,33,24),
    Limbus=(51,35,23),Iris=(103,69,34),Eye=(203,190,164),Welt=(79,49,32),Jerkin=(70,47,38),
    Skirt=(70,47,38),Rope=(161,119,57),Boot=(30,26,27),Sole=(21,18,17),Cuff=(38,31,29),
    Hem=(89,89,89),Mantle=(98,98,98),Collar=(103,103,103),Lining=(65,65,65),Pouch=(90,90,90),
    Trousers=(91,91,91),Staff=(151,111,75))

def raster(uv,width,height):
    # Positive Blender UV triangles. Preserve a unique face at each covered texel.
    face=np.full((height,width),-1,dtype='i')
    for i,(a,b,c) in enumerate(uv*[width,height]):
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        r=(np.stack([x,y],-1)+.5-a)@np.linalg.inv(np.stack([b-a,c-a]))
        ok=(r>=0).all(-1)&(r.sum(-1)<=1)
        face[height-1-y[ok],x[ok]]=i
    return face

def ramps():
    native=P.parent/'mm6_pmn2/native_variants'
    names=sorted({f.stem.rsplit('_',1)[0] for f in native.glob('*.png')})
    palettes=dict(pmn2_a=801,pmn2_b=802,pmn2_c=803)
    seq=[]
    stats={}
    for name in names:
        rgb=np.stack([np.asarray(Image.open(native/f'{name}_{i}.png').convert('RGBA')) for i in palettes.values()])
        assert np.all(rgb[:,:,:,3]==rgb[0,:,:,3])
        changed=(rgb[0,:,:,3]>0)&(rgb[:,:,:,:3]!=rgb[0,:,:,:3]).any((0,3))
        assert changed.any()
        stats[name]=int(changed.sum())
        seq.append(rgb[:,changed,:3])
    paired=np.concatenate(seq,axis=1)
    raw={f'p{k}':v/255. for k,v in zip(palettes.values(),paired)}
    raw.update(region_names=['cloth'],region=np.zeros(paired.shape[1],int))
    np.savez(work/'native_pixels.npz',**raw)
    # Use the approved input luminance span until the real paint exists.
    doc=Glb(root/'assets_source/worlds/mm6/models/mm6_pmn2.glb').json
    original={m['name']:m['extras']['openyamm_region_ramps'] for m in doc['materials'] if m['name'] in
              ['Mage_A','Mage_D']}
    domain=np.array(original['Mage_A'][0]['range'])
    neutral=(1.055*domain**(1/2.4)-.055)[:,None]*np.ones(3)
    dyes=transfer_ramps(neutral,dict(cloth=np.ones(2)),raw,dict(cloth='cloth'),palettes,801,
                        chroma=1.1,percentiles=(0,100))
    dyes['pmn2_d']=original['Mage_D']
    assert all(len(r)==1 and len(r[0]['colors'])==16 and r[0]['range']==domain.tolist() for r in dyes.values())
    (review/'native.json').write_text(json.dumps(dict(frames=stats,changed_pixels=sum(stats.values()),
                    palette_triplets=len(np.unique(paired.transpose(1,0,2),axis=0))),indent=2))
    entry=dict(base='Mage_A',prefix='Mage',mask='pmn2_region_mask.png',regions=['cloth'],palettes=palettes,ramps=dyes)
    (tex/'pmn2_ramps.json').write_text(json.dumps(dict(variants=list(dyes),materials=[entry]),indent=2))
    print(len(names),sum(stats.values()),[r[0]['colors'][6] for r in dyes.values()])

if __name__=='__main__':
    tex.mkdir(exist_ok=True)
    ramps()
    (review/'regions.json').write_text(json.dumps({tag:dict(base=colours[tag],faces=int((parts==tag).sum()),
            dyed=bool(cloth[parts==tag][0])) for tag in np.unique(parts)},indent=2))
    for name,width,height in [('body',2048,2048),('head',1024,1024),('staff',256,1024)]:
        src=np.load(work/f'{name}_uv.npz')
        ids=raster(src['uv'],width,height)
        valid=ids>=0
        assert valid.mean()>.65
        np.save(work/f'{name}_faces.npy',ids)
        index=pad(ids,valid)
        labels=parts[src['which']] if name!='staff' else ['Staff']*len(src['uv'])
        rgb=np.array([colours[k] for k in labels],dtype=np.uint8)[index]
        Image.fromarray(rgb).save(tex/f'{name}_preview.png')
        if name=='body':
            mask=cloth[src['which']][index]
            rv.write_mask([mask],tex/'pmn2_region_mask.png',1024)
            assert np.any(mask) and not mask.all()
