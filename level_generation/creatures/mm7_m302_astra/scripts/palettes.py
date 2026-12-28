"""One pair of ramps per skin, sampled from the actual MM7 ACT files."""
from common import *
from PIL import Image
from scipy.spatial import cKDTree
import hashlib,yaml
D=P.parent/'mm7_m302'
source=json.loads((D/'sources.json').read_text())
swatches={}
looks=['m302_'+l+str(k) for l in 'abc' for k in (1,2,3)]
engine=repo/'assets_dev/engine'
def descriptors(path):
    lines=path.read_text().splitlines()
    # The layer append uses the base table's header (SpriteStanding in column 12).
    return {int(c[0]):(c[1],c[11]) for c in (s.split('\t') for s in lines) if c[0].isdigit()}
base=descriptors(engine/'data_tables/monster_descriptors.txt')
for mid in range(322,331):
    standing=base[mid][1]
    groups=yaml.safe_load((engine/f'rendering/sprite_frames/monsters/{standing[:-1]}.yml').read_text())['sprites']
    frames=next(s['frames'] for s in groups if s['sprite_name']==standing)
    assert frames[0]['texture_name']=='m302sa'
    pid,={f['palette_id'] for f in frames}
    meta=source['palette_sources'][str(pid)]
    raw=(repo/meta['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==meta['sha256']
    swatches[pid]=np.frombuffer(raw[:768],np.uint8).reshape(256,3)
assert len(swatches)==len(looks)
def bitmap(pid,i=0):
    native=np.array(Image.open(D/f'native/m302sa{i}.png'))
    d,k=cKDTree(swatches[58]).query(native[:,:,:3])
    assert not d.max()
    return Image.fromarray(np.dstack([swatches[pid][k],native[:,:,3]]))
def linear(s):
    s=np.clip(s/255,0,1)
    return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def ramp(c,ix,white,knit=False):
    colors=c[ix].astype(float)
    colors=colors[np.argsort(colors@[.2126,.7152,.0722])]
    # Preserve the white yarn highlights. Dark wool needs more light to show its twist.
    stops=np.linspace(0,1,16)
    bright=np.stack([np.interp(stops**.81,np.linspace(0,1,len(colors)),x) for x in colors.T],1)
    gain=np.interp(bright.max(),[45,104,161,235,255],[1.49,1.39,1.22,.96,.93])
    table=bright*gain+(stops[:,None]**3)*[18,16,14]+np.array([6,5,5])
    if white:table=.84*table+47
    if knit:
        # Keep the native shadow and let the stitch crowns take the extra light.
        lift=np.interp(stops,[0,.15,.4,.7,1],[0,.25,.58,.82,1])
        table=colors[0]+(table-colors[0])*lift[:,None]
        assert np.array_equal(table[0],colors[0])
    return dict(range=[.018,.56] if white else [.047,.62],colors=linear(table).round(6).tolist())
def ramps():
    cloth=[180,226,182,183,195,193,201,218,192,209,196,219,228,200,225,204,214,213,224]
    hair=np.arange(118,136)
    return {name:[ramp(c,cloth,pid==310,True),ramp(c,hair,pid==307)] for name,(pid,c) in zip(looks,swatches.items())}
if __name__=='__main__':
    data=ramps()
    assert len(data)==9
    (P/'textures/m302_ramps.json').write_text(json.dumps(dict(palettes=list(swatches),skins=data),indent=1))
    for k,p in zip(looks,swatches):print(k,p,*[np.rint(np.array(r['colors'])[7]**(1/2.2)*255).astype(int) for r in data[k]])
