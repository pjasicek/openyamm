"""Cross-check the delivery GLB, measurement files and all 72 cells of the final sheet."""
from surface4d import *

def receipt(key):
    return json.loads((results/f'{key}.json').read_text())

path=P/'export'/actor
assert path.read_bytes()==(folder/actor).read_bytes()
assert identity(path,True).items()<=receipt('identity').items()
for i in [0,1,2]:
    data=receipt(f'reimport{i}')
    assert len(data)==11 and sum(v['keys'] for v in data.values())==(385 if i else 885)
    assert max(v['max_error_mm'] for v in data.values())<.04
    if i:
        assert receipt('surface')[str(i)]['4d']['triangles']+counts[i-1]-receipt('surface')[str(i)]['4c']['triangles']==receipt('gates')['levels'][str(i)]['triangles']
viewer=receipt('viewer')
assert viewer['ready']=='true' and viewer['switched']==176 and not viewer['failed'] and not viewer['consoleErrors']
manifest=json.loads((R/'viewer/manifest.json').read_text())
assert manifest['revision']=='Astra S4d' and len(manifest['models'])==16
for model in manifest['models']:
    assert hashlib.sha256((R/'viewer'/model['url'].split('?')[0]).read_bytes()).hexdigest()==model['sha256']
y=65
pixels=np.array(Image.open(results/'faces.png'))
for size in [450,300,180,72]:
    y+=40
    w,h=np.ceil(np.array([234,282])*size/1700).astype(int)
    for angle in [0,-35,35]:
        for j in range(6):
            x=257+j*260-2*w
            tile=pixels[y:y+4*h,x:x+4*w]
            assert tile.shape==(4*h,4*w,3) and np.ptp(tile)>80
            assert np.array_equal(tile,tile[::4,::4].repeat(4,axis=0).repeat(4,axis=1))
        y+=4*h+6
    y+=15
assert y==len(pixels)
print('Export verified, 72 nearest-neighbour crops, 3 reimports and 176 viewer switches.')
