import json
from panel import *
from PIL import Image
a=np.load(W/'Standing.npz')
v=skin(a['x'][0],a['r'][0]);i=s['panels'][0]
sel=T[(T.min(1)>=i)&(T.max(1)<i+110)]
a,b=v[sel[:,[0,1,1,2,2,0]].reshape(-1,2)].transpose(1,0,2)
src=np.stack([np.asarray(Image.open(P.parent/f'mm6_nobl/native_variants/noblsta0_{k}.png').convert('RGB')) for k in range(777,779)],axis=2).astype(float)
red,blue=src.transpose(2,3,0,1)
result=[]
for y in [142,159,179]:
 z=(269-y)*1700/267
 mask=(red[0]>red[1]+15)&(blue[2]>blue[0]+15)
 k=np.where(mask[y])[0]
 u=(z-a[:,2])/(b[:,2]-a[:,2]+1e-14)
 w=np.ptp((a+u[:,None]*(b-a))[(u>=0)&(u<=1),0])
 result.append(dict(row=y,z=round(z,1),sprite_px=int(np.ptp(k)+1),standing_px=round(w*267/1700,2),error=round(w*267/1700/(np.ptp(k)+1)-1,4)))
print(result)
(R/'s3/panel.json').write_text(json.dumps(result,indent=2))
assert max(abs(q['error']) for q in result)<=.05
