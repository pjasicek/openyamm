from studio import *
from sheets import Glb
m=Glb(P.parents[2]/'assets_source/worlds/mm6/models/mm6_dru1.glb')
p=m.json['meshes'][0]['primitives'][0]
def attr(k):return m.accessor(p['attributes'][k])
t=m.accessor(p['indices']).reshape(-1,3).astype(int)
def world(x):return x[:,[0,2,1]]*[1,-1,1]
v=world(attr('POSITION'))
n=world(attr('NORMAL'))[t]
u=attr('TEXCOORD_0')[t]
base=img(m,0).convert('RGB')
print(img(m,3).mode,img(m,3).getextrema())
mask=img(m,3).convert('RGB').resize(base.size)
print(base.size,np.asarray(mask).max((0,1)))
core=(v,t,n,u)
pics=[]
Y=rv.LUMA
before=Image.open(out/'ingame/before/01-close.png')
gold=np.asarray(before)[570:589,1273:1292,:3].mean((0,1))@Y
x,z=np.meshgrid(np.arange(310),np.arange(600))
q,b=camera(v,0,(0,0,.849))
xyz=q[t]*[600/1.84,-600/1.84,-1]+[155,300,6]
coords=[buffer(xyz,k,310,600) for k in u.transpose(2,0,1)]
crops=dict(thigh=(118,280,130,360),scales=(142,261,166,300),boot=(109,480,124,542),
           gold=(145,207,165,223),cloak=(204,304,218,419),hood=(143,27,166,42),hair=(129,79,138,111),face=(146,65,161,75))
results={}
for i in range(3):
    ramps=m.json['materials'][i]['extras']['openyamm_region_ramps']
    print(len(ramps))
    texels=ramp(np.asarray(base),np.asarray(mask),ramps)
    sample=texels[(coords[1]*2048).astype(int),(coords[0]*2048).astype(int)]
    for (name,(x0,y0,x1,y1)),game in zip(crops.items(),[154,33,37,gold,[69,None,45][i],[81,37,28][i],85,np.asarray(before)[428:452,1250:1272,:3].mean((0,1))@Y]):
        if i and name not in ('cloak','hood'):continue
        color=sample[y0:y1,x0:x1].mean((0,1))
        value=float(color@Y)
        key=name+('ABC'[i] if name in ('cloak','hood') else '')
        results[key]=dict(mean=color.tolist(),Y=value,measured=game,factor=game/value if game else None)
        print(key,color.round(),round(value,2),round(game/value,3) if game else None)


(folder/'installed.json').write_text(json.dumps(results,indent=2))
