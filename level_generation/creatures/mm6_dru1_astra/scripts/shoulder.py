from poses import *
photos=[]
for e in [0,30]:
    for a in range(0,360,30):
        cam=unit([np.sin(np.radians(a)),-np.cos(np.radians(a)),np.tan(np.deg2rad(e))])
        photos.append(view(cam,(0,0,1.365),.21,(356,176)))
mosaic(photos,4,'shoulder_drape')
arcs=np.array(section['arch'])
for side in arcs:
    print('half arch',side.shape)
print('outer shoulder rail direction change')
for rail in section['rails']:
    d=unit(np.diff(V[rail[0]],axis=0))
    print(np.degrees(np.arccos((d[:-1]*d[1:]).sum(1))))
