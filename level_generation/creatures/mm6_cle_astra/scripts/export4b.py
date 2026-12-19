"""Repack only selected maps and material values, comparing every other view against S4."""
from pathlib import Path
import copy,hashlib,json,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb,write_glb
w=P/'work/s4b'
old=w/'original'
tex=P/'textures'
out=P/'review/s4b'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
original={'mm6_cle.glb':'4a5c55d7cacfb7d4d8abcde59069f8d30242032d8f70ebd412460d7d4a00561a',
          'mm6_cle_staff_astra.glb':'c9f8745f7e79df8426a9212fe318744a6e00965dd50727ae249c86110689faf1'}
ramps=json.loads((tex/'cle_ramps.json').read_text())['materials'][0]['ramps']
prev=json.loads((old/'textures/cle_ramps.json').read_text())['materials'][0]['ramps']
for k,values in ramps.items():
    n=3 if k=='cle_c' else 4
    assert values[:n]==prev[k][:n]
def raw(buf,v):
    start=v.get('byteOffset',0)
    return buf[start:start+v['byteLength']]
def repack(name):
    assert digest(old/name)==original[name]
    staff='staff' in name
    d,b=read_glb(old/name)
    doc=copy.deepcopy(d)
    replacements={}
    maps={k:(tex/(k+'.png')) for k in ('cle_basecolor','cle_head_basecolor','cle_head_normal','cle_staff_basecolor')}
    for level in (2,3):
        for i,stem in enumerate(('cle_A','cle_head')):
            for kind in (('basecolor','normal') if i else ('basecolor',)):
                maps[f'{stem}_lod{level}_{kind}']=w/f'balanced/lod{level}_p{i}_{kind}.png'
    for im in d['images']:
        if im['name'] in maps:
            replacements[im['bufferView']]=maps[im['name']]
    assert len(replacements)==(1 if staff else 9)
    for m in doc['materials']:
        m['pbrMetallicRoughness']['metallicFactor']=0.
        m['extras']['openyamm_specular']=0. if m['name'].startswith('cle_head') else .09
        if m['name'].startswith('cle_C'):
            assert m['extras']['openyamm_region_ramps']==prev['cle_c']
            m['extras']['openyamm_region_ramps']=ramps['cle_c']
    buf=bytearray()
    for i,view in enumerate(doc['bufferViews']):
        buf.extend(bytes(-len(buf)%4))
        payload=replacements[i].read_bytes() if i in replacements else raw(b,view)
        view.update(byteOffset=len(buf),byteLength=len(payload))
        buf.extend(payload)
    path=P/'export'/name
    write_glb(path,doc,buf)
    new,packed=read_glb(path)
    assert new==doc
    for key in d.keys()-{'buffers','bufferViews','materials'}:
        assert d[key]==new[key],key
    for i,v in enumerate(new['bufferViews']):
        expected=replacements[i].read_bytes() if i in replacements else raw(b,d['bufferViews'][i])
        assert raw(packed,v)==expected
    info=dict(sha256=digest(path),source_s4=original[name],bytes=len(path.read_bytes()),
              preserved_views=len(d['bufferViews'])-len(replacements),
              maps=[im['name'] for im in d['images'] if im['bufferView'] in replacements])
    print(name,info,flush=True)
    return info
(out/'exports.json').write_text(json.dumps({name:repack(name) for name in original},indent=2)+'\n')
