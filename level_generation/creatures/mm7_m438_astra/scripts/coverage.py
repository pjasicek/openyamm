"""Additional full-key visibility check. Compare first two-sided and first front-face depths on a 14 mm grid."""
from view import *
from bvh import Tree
S=242
def check(v,camera,faces):
    p=v@camera
    p[:,:2]=p[:,:2]/[.014,-.014]+S/2
    p[:,2]+=32
    p=np.ascontiguousarray(p,'d')
    ids=np.empty((S,S),'i');bary=np.empty((S,S,2),'f')
    z=np.zeros((2,S,S),'f')
    for j in range(2):
        raster(S,len(faces),*[arr.ctypes.data for arr in (faces,p,ids,bary,z[j])],bool(j))
    hit=z[1]>0
    bad=hit&(z[0]<z[1]/(1+.025*z[1]))
    failed=0
    if bad.any():
        # Use the lead probe's 1 mm allowance for a front face lining the first hit.
        vertices=v@camera
        e=vertices[faces[:,1:]]-vertices[faces[:,:1]]
        front=np.cross(e[:,0],e[:,1])[:,2]>0
        y,x=np.where(bad)
        points=np.c_[(x+.5-S/2)*.014,(S/2-y-.5)*.014,1/z[1,y,x]-32]
        d=Tree(vertices,faces[front]).near(points)[0]
        for j in range(len(d)):
            face=faces[ids[y[j],x[j]]]
            with (D/f'first_hits{level}.txt').open('a') as log:
                print(label,i,parts[face[0]],face.tolist(),round(1000*d[j],3),file=log)
        failed=(d>.001).sum()
    return hit.sum(),failed
for model in (g,prop):
    for surface in model.j['meshes'][:4]:
        for prim in surface['primitives']:
            if model==g:
                assert sorted(i for m in prim['extensions']['KHR_materials_variants']['mappings'] for i in m['variants'])==[0,1,2]
# Even a missed hairline fails the boundary test. UV splits share exactly the same deformed vertex.
e=tri[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
assert np.array_equal(np.sort(e[:,0]*len(parts)+e[:,1]),np.sort(e[:,1]*len(parts)+e[:,0]))
print('LOD',level,'closed and oriented. All three body variants on every colour primitive.',flush=True)
views=[Rotation.from_euler('ZX',[az,el],degrees=True).as_matrix()[:,[0,2,1]] for el in [-25,15] for az in range(0,360,60)]
views.extend(Rotation.from_euler('ZX',[0,el],degrees=True).as_matrix()[:,[0,2,1]] for el in [-60,60])
(D/f'first_hits{level}.txt').write_text('clip frame region triangle distance_mm\n')
for label in (['Death'] if '--fall' in sys.argv else labels):
    count=len(frames(label)[0]);hits=holes=0
    for i in range(29 if '--fall' in sys.argv else 0,count):
        v=pose(label,i)[0]
        for sub,faces in [(v[:n],tri[:len(f)]),(v[n:],tri[len(f):])]:
            vv=v-(sub.max(0)+sub.min(0))/2
            for camera in views:
                a1,b1=check(vv,camera,faces);hits+=a1;holes+=b1
    print(label,count,hits,holes,flush=True)
    assert holes==0,(level,label,holes)
