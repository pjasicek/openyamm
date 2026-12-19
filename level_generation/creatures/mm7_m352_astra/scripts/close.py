"""Clean clay close-ups for the paint handoff and a look at the moving lower edge."""
from strips import *
from sheets import grid,photo,surface
q=np.load(work/'Standing_actual.npy')[0]
rows=[]
for j,side in [(0,1),(5,-1)]:
    center=q[np.ravel(paths[j+1])].mean(0)+[0,14,24]
    rows.append([render(q,T,side*a,435,480,154,center,0,True) for a in [0,42,90,315]])
page('fist',rows,['Left   /   Standing','Right   /   Standing'])
plates=[]
for name,angle,center,span in [('Head',-30,(0,0,1520),290),('Left palm',-114,(375,-34,827),240),
                               ('Right hand',-66,(-375,-34,827),240)]:
    mask=None if name=='Head' else np.isin(tags,['Hand','Nail','Arm'])&(V[T[:,0],0]*center[0]>0)
    plates.append((name,photo(V,angle,630,750,center,span,mask=mask,normals=src['normals'])[0]))
grid('clay_close',3,plates)
ids=np.array([i for g in json.loads((work/'locks.json').read_text())['ends'] for i in g])
rows=[]
for role,frames,angle in [('Hit',[0,10,19,30],105),('Death',[0,36,55,72],152)]:
    v=np.load(work/(role+'_actual.npy'))
    r=np.load(work/(role+'_poses.npz'))
    i=keys.index('Spine3')
    local=(v[:,ids]-1000*r['X'][:,None,i])@r['R'][:,i]
    print(role,'width',np.ptp(local[:,:,0],axis=1)[[0,-1]],'peak lift',np.ptp(local[:,:,1].mean(1)))
    rows.append([render(v[f],T,angle,410,438,600,v[f,ids].mean(0)+[0,0,80],0,True) for f in frames])
page('hair_motion',rows,['Hit   /   0, 5, 9.5, 15','Death   /   0, 18, 27.5, 36'])
