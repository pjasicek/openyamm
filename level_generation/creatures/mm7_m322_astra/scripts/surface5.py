"""Check the material changes at covered texel centres, excluding mixed edge pixels."""
from texels import P,sample
from scipy.ndimage import binary_erosion
import json
import numpy as np
from PIL import Image

report={}
for part,n in [('body',2048),('head',1024)]:
    face,xyz,inside=sample(part,n)
    tags=np.load(P/f'work/{part}_uv.npz')['tags']
    x,y,z=xyz.transpose(2,0,1)
    q=abs(x)
    def tagged(words):
        return np.isin(tags,words.split())[face]
    if part=='body':
        regions={'neck':tagged('Neck'),'shoulders':tagged('Arm')&(z>1360),'hands':tagged('Hand'),
                 'chest':tagged('Skin')&(z>1320)&(y<0),'vest':tagged('Vest'),'laces':tagged('Cord')}
    else:
        regions={'cheeks':tagged('Face')&(q>25)&(q<48)&(z>1591)&(z<1614)&(y<-32),
                 'nose':tagged('Face')&(q<10)&(z>1590)&(z<1623)&(y<-78),
                 'forehead':tagged('Face')&(q<31)&(z>1657)&(z<1678),
                 'ear':tagged('Ear'),'eyes':tagged('Eye Iris Pupil Limbus'),
                 'lips':tagged('Lip'),'hair':tagged('Hair')}
    for root,label in [(P/'work/original_s4','installed'),(P,'revised')]:
        def read(kind):
            return np.array(Image.open(root/f'textures/{part}_{kind}.png'))
        rgb,orm,normal=map(read,('basecolor','orm','normal'))
        assert not orm[:,:,2].any()
        for name,mask in regions.items():
            use=binary_erosion(mask&inside,iterations=2)
            srgb=rgb[use].mean(0)
            luma=srgb@[.2126,.7152,.0722]
            spec,rough,_=orm[use].mean(0)/255
            xy=normal[use,:2]/127.5-1
            rms=np.sqrt((xy**2).sum(1).mean())
            row=report.setdefault(name,{})
            row[label]=dict(texels=int(use.sum()),luma=round(luma,2),saturation=round(1-srgb.min()/srgb.max(),4),
                            specular=round(spec,4),roughness=round(rough,4),normal_xy_rms=round(rms,5))
            if label=='revised':
                row['luma_change_pct']=round(100*(luma/row['installed']['luma']-1),2)
                print(name,row['luma_change_pct'],round(spec,3),round(rough,3),row['installed']['normal_xy_rms'],round(rms,5))
(P/'review/s5/materials.json').write_text(json.dumps(report,indent=2))
assert max(abs(q['luma_change_pct']) for q in report.values())<=10
for name in ['cheeks','forehead','nose','hands','shoulders']:
    assert report[name]['revised']['normal_xy_rms']>report[name]['installed']['normal_xy_rms']
for name in ['vest','laces']:
    assert abs(report[name]['luma_change_pct'])<.1
