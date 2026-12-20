"""Pre-UV clay comparisons on the bind geometry."""
from poses import grid,photo,surface,work,folder,unit,tri,np
out=folder/'s2c'
out.mkdir(exist_ok=True)
v,normals,tags=surface['v'],surface['normals'],surface['tags']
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
