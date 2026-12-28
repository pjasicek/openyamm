"""Derive the three dye ramps and proposal from the live rows and native colours."""
import difflib,os,re,json,yaml
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
A=P.parents[2]/'assets_dev'
R=P/os.getenv('NATF_DIR','ready')
STRIDES=json.loads((P/'scripts/strides.json').read_text())      # measured on the final clips (gait_gate.py)
path='worlds/mm6/models/actors.yml'
def linear(v):
    x=np.asarray(v)/255.
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(v):
    x=np.clip(v,0,1)
    return 255*np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def levels():
    rows=(A/'engine/data_tables/monster_descriptors.txt').read_text(errors='replace').splitlines()
    frames=(A/'engine/rendering/sprite_frame_data_common.yml').read_text()
    palettes=[]
    for i in range(604,607):
        row=next(row.split('\t') for row in rows if row.startswith(str(i)+'\t'))
        stand=row[11].lower()
        palette=int(re.search('sprite_name: "'+stand+'".*?palette_id: (\\d+)',frames,re.S)[1])
        print(i,row[1],stand,palette)
        palettes.append(palette)
    assert palettes==[795,796,797]
    native=P.parent/'mm6_natf/native_variants'
    colors=np.concatenate([np.stack([np.asarray(Image.open(native/f'natfsta{a}_{k}.png').convert('RGB')).reshape(-1,3) for k in palettes],1) for a in range(5)])
    dye=colors[np.any(colors[:,0]!=colors[:,1],axis=1)]
    samples=np.unique(dye.reshape(-1,9),axis=0).reshape(-1,3,3)
    weights=[.2126,.7152,.0722]
    lum=linear(samples[:,1])@weights
    order=np.argsort(lum)
    print(samples[order].reshape(-1,9))
    return samples[order],lum[order]
def ramps():
    samples,lum=levels()
    grid=np.linspace(.001,.37,16)
    out={}
    for i,skin in enumerate(['natf_a','natf_b','natf_c']):
        # Omit yellow-lit outliers on the olive ramp. The engine supplies sunlight.
        valid=(samples[:,1,0]<=samples[:,1,1]) | (i!=1)
        weight=np.exp(-((grid[:,None]-lum)/(grid[:,None]*.19+.004))**2)*valid
        stops=weight@linear(samples[:,i])/weight.sum(1,keepdims=True)
        out[skin]=[dict(range=[.001,.37],colors=stops.round(7).tolist())]
        print(skin, srgb(stops[[1,4,8,15]]).round().astype(int).tolist())
    (P/'work/ramps.json').write_text(json.dumps(out,indent=2))
def rows():
    before=(A/path).read_text()
    after=before
    for prop in ['blade','shield']:
        key='mm6_natf_'+prop
        assert after.count(key+'.glb')==3
        after=after.replace(key+'.glb',key+'_astra.glb')
    # the strides of the three rows of this model only
    rows_=re.split(r'(?m)^(?=- descriptor: )',after)
    for i,row in enumerate(rows_):
        if 'worlds/mm6/models/mm6_natf.glb' not in row:continue
        for key,(old,new) in STRIDES.items():
            assert row.count(f'    {key}: {old}\n')==1,(key,old)
            row=row.replace(f'    {key}: {old}\n',f'    {key}: {new}\n')
        rows_[i]=row
    after=''.join(rows_)
    patch=difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/assets_dev/'+path,'b/assets_dev/'+path)
    (R/'actors_rows.patch').write_text(''.join(patch))
    return after
if __name__=='__main__':
    ramps()
    rows()
