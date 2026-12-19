"""Cross-check the receipts for the same final three levels and the 1x / 3x rows."""
from export4c import *
import csv
counts=[3600,1400,1100]
def receipt(name):return json.loads((out/(name+'.json')).read_text())
assert receipt('identity')==identity(P/'export'/actor)
viewer=receipt('viewer')
assert viewer['ready']=='true' and viewer['switched']==176 and not viewer['failed'] and not viewer['consoleErrors']
with (out/'scores.tsv').open() as stream:table=list(csv.DictReader(stream,delimiter='\t'))
assert len(table)==3
gates=receipt('gates')
for i in [0,1,2,3,5,6,7]:
    data=receipt(f'reimport{i}')
    assert len(data)==11 and sum(a['keys'] for a in data.values())==(385 if i else 885)
    err=max(a['max_error_mm'] for a in data.values())
    assert err<.04
    print(i,'parity',err)
    if not i or i>=5:continue
    level=gates['levels'][str(i)]
    assert level['triangles']==gates['levels'][str(i+4)]['triangles']==counts[i-1]
    means=receipt(f'means{i}')
    for k in ['sRGB_error','linear_Y_error']:
        error,region=max((a[k],key) for key,a in means.items())
        print(i,region,k,error)
        assert error<.03
    poses=receipt(f'poses{i}')
    scores=np.max(poses['outline_pct'],0)
    print('outlines',scores)
    cap=[0,2,4,5][i]
    assert float(table[i-1]['outline_pct'])<=cap and scores[poses['columns'].index(counts[i-1])]<=cap
    assert len(poses['poses'])==7
    # The first contact sheet is about 115 MP before compression.
    Image.MAX_IMAGE_PIXELS=150000000
    with Image.open(out/f'LOD{i}.png') as sheet:
        y=62
        for j in range(7):
            with Image.open(work/f'row_{i}_0_{j}_0.png') as cell:
                w,h=cell.width*7,cell.height
            x=(sheet.width-w)//2
            old=sheet.crop((x,y+36,x+w,y+36+h))
            x=(sheet.width-w*3)//2
            big=sheet.crop((x,y+h+78,x+w*3,y+h+78+h*3))
            assert big.tobytes()==old.resize(big.size,Image.Resampling.NEAREST).tobytes()
            y+=4*h+90
        assert y==sheet.height
        print('sheet',sheet.size)
