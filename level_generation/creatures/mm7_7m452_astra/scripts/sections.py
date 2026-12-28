"""Track the same elbow and forearm skin sections through all the poses.
Use the smaller caliper diameter in the best fit plane of each section."""
from actor import *

def width(points):
    pts = points - points.mean(0)
    axes = np.linalg.svd(pts, full_matrices=False)[2]
    theta = np.arange(90) * np.pi/90
    return np.ptp(pts @ axes[:2].T @ np.array([np.sin(theta),np.cos(theta)]),axis=0).min()

def sections(side):
    s = 'B_'+side+'_'
    base = np.linalg.inv(body.ib)
    elbow,hand = [C@base[names.index(s+n),:3,3] for n in ('Forearm','Hand')]
    axis = hand-elbow
    axis /= np.linalg.norm(axis)
    edges = fast.edges(F[tags=='Skin'])
    u = (body.V @ C.T-elbow)@axis
    local = ids(s+'Forearm')|ids(s+'UpperArm')
    edges = edges[local[edges].all(1)]
    a,b = edges.T
    result=[]
    print(side,'end of skin under cuff in mm',round(u[edges].max()*1000,2),file=out)
    for d in (-30,-15,0,15,30,45,60,75,90,105,120):
        mask = (u[a]-d/1000)*(u[b]-d/1000)<0
        l,r = a[mask],b[mask]
        assert len(l)>=6
        mix = ((d/1000-u[l])/(u[r]-u[l]))[:,None]
        def ring(v,l=l,r=r,mix=mix):
            return v[l]+mix*(v[r]-v[l])
        restWidth = width(ring(body.V))*1000
        result.append((d,ring,restWidth))
    return result

with open(O/'checks/sections.txt','w') as out:
    both = {s:sections(s) for s in 'LR'}
    for clip in body.clips:
        time,world = g.world(clip)
        mesh = [vertices(world,i) for i in range(len(time))]
        for s,tests in both.items():
            for d,ring,baseline in tests:
                widths = np.array([width(ring(v))*1000 for v in mesh])
                assert widths.min() >= .80 * baseline, (clip,s,d,widths.min()/baseline)
                print(clip,s,d,'mm along arm, rest %.2f minimum %.2f ratio %.3f frame %d' %
                      (baseline,widths.min(),widths.min()/baseline,widths.argmin()),file=out)
