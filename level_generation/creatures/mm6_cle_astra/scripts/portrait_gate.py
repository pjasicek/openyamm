"""Recheck the fixed portrait cameras against the edited bind."""
import numpy as np,json
from pathlib import Path
from PIL import Image
from cameras import projections,points,height
p=Path(__file__).resolve().parents[1]
out=p/'review/s3'
stats=json.loads((p/'work/mesh.json').read_text())
xyz=np.load(p/'work/bound.npz')['v']*1750/1.578
stats['landmarks_mm']={k:xyz[i] for k,i in stats['landmark_vertices'].items()}
checks={}
for i in range(6,11):
    path=next((p/'references_hd').glob(f'{i:02}*.png'))
    ref=Image.open(path)
    im=Image.open(out/path.name).resize(ref.size,Image.Resampling.LANCZOS)
    a,b=[np.array(pic.getchannel('A'))>127 for pic in (im,ref)]
    iou=float((a&b).sum()/(a|b).sum())
    projected=projections(i,stats)
    errors={}
    for k,target in points.get(i,{}).items():
        key=k+'_R' if i==10 and k+'_R' in projected else k
        errors[k]=float(np.linalg.norm(np.subtract(projected[key],target))*100/height[i])
    checks[i]=dict(iou=iou,error_pct=errors)
    print(i,iou,len(errors),max(errors.values(),default=0))
    assert i==9 or (iou>=.93 and len(errors)>=30 and max(errors.values())<=2.5)
(out/'portraits.json').write_text(json.dumps(checks,indent=2))
