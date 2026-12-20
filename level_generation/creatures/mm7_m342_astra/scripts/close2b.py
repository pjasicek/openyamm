"""Pre-UV clay comparisons on the bind geometry."""
from poses import grid,photo,surface,work,folder,unit,tri,np
out=folder/'s2b'
out.mkdir(exist_ok=True)
v,normals,tags=surface['v'],surface['normals'],surface['tags']
def details():
    h=unit(np.array([.425,-.15,-.893]))
    back=unit(np.cross(h,[.56,.82,.22]))
    hands=[]
    for side,name in [(1,'Left'),(-1,'Right')]:
        mirror=np.array([side,1,1])
        center=([351,1,940]+h*83)*mirror
        mask=np.isin(tags,['Arm','Hand','Nail'])&(side*v[tri,0].mean(1)>0)
        for label,f in [('back',back),('palm',-back),('edge',np.cross(back,h))]:
            x,y,z=f*mirror
            img=photo(v,np.degrees(np.arctan2(x,-y)),440,570,center,236,np.degrees(np.arcsin(z)),
                      normals=normals,up=-h*mirror,mask=mask)[0]
            hands.append((img,name+'   /   '+label))
    grid(hands,3,out/'hands_clay.png')

details()
ref=np.load(work/'mm6_pfem.npz')
tiles=[]
for distance in (1000,1500):
    for pitch in (0,35):
        for own in (True,False):
            q=v if own else ref['v']
            label='M342' if own else 'pfem'
            opts=dict(mesh=tri,normals=normals) if own else dict(mesh=ref['tri'],normals=ref['normals'])
            for angle in (-25,0,25):
                center=[0,0,q[:,2].max()-149]
                im=photo(q,angle,360,342,center,distance*.37,pitch,distance,**opts)[0]
                tiles.append((im,f'{label}    {distance/1000:.1f} m    elevation {pitch}°    yaw {angle:+}°'))
grid(tiles,3,out/'head_clay.png')
