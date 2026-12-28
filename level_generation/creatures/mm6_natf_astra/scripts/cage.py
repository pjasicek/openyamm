from geo import *
from glblib import Glb
m=Mesh.load(P/'work/body.npz')
v,f,c=m.p['Body']
x,y,z=v.T
d=np.load(P/'work/body_rig.npz')
def weights(stems):return d['W'][:,[str(n).startswith(stems) for n in d['bn']]].sum(1)
hand=weights(('finger','metacarpal','wrist'))
arm=weights(('shoulder','lowerarm','upperarm'))+hand
q=np.ones(len(v))
q[z<.085]=3
q[z>1.47]=.12
q[(z>1.465)&(z<1.628)&(y<-.085)]=14
q[(z>1.485)&(z<1.60)&(y<-.115)]=36
q[hand>.2]=7
q[weights('finger')>.35]=12
q[(z>.81)&(z<.96)&(arm<.3)]=.5
np.savez(P/'work/q.npz',**{'Skin|v':v,'Skin|f':tri(f),'Skin|q':q,'Skin|n':[6100,50]})
for n,(b,f,c) in m.p.items():print(n,b.min(0).round(4),b.max(0).round(4),b.mean(0).round(4))
for h in [.10,.13,.16,.53,.6,.7,.75,.80,.85,.9,.95,1,1.04,1.1,1.13,1.17,1.21,1.24,1.26,1.29,1.33,1.36,1.39,1.42,1.45,1.47,1.5,1.55,1.6,1.64]:
 b=v[(x>0)&(abs(z-h)<.013)&(arm<.3),:2]*1000
 if len(b): print(h,*np.round([*b.min(0),*b.max(0)]).astype(int))
for k in 'fm':
 g=Glb(P.parents[2]/f'assets_source/worlds/mm6/models/mm6_nat{k}.glb')
 print([g.d['nodes'][i]['name'] for i in g.d['skins'][0]['joints'] if 'Finger' not in g.d['nodes'][i]['name']][:36])
