"""Additional measurements for the lead's revised brief."""
from inputs import *
from scipy.spatial import cKDTree
s=np.load(work/'surface.npz')
sec=json.loads((work/'sections.json').read_text())
v,t,tags=s['v'],s['tri'],s['tags']
def vertices(tag):return np.unique(t[tags==tag])
outer,inner=sec['cape'][-2:]
def length(v):return np.linalg.norm(v,axis=-1)
def samples(tri,n):
    return np.concatenate([a*i/n+b*j/n+c*(n-i-j)/n for i in range(n+1) for j in range(n+1-i)
                           for a,b,c in [tri.transpose(1,0,2)]])
def rope():
    end=min(vertices('Rope'))
    leather=t[np.isin(tags,['Skirt','Jerkin'])]
    tree=cKDTree(samples(v[leather],32))
    cord=v[end:end+165].reshape(-1,5,3)
    gap=tree.query(cord)[0].min(1)
    return gap
edges={}
for i,f in enumerate(t):
    for k,j in zip(f,np.roll(f,1)):edges.setdefault(tuple(sorted((k,j))),[]).append(i)
normal=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
normal/=length(normal)[:,None]
angles=[]
for edge,pair in edges.items():
    if len(pair)!=2:continue
    a,b=pair
    if {tags[a],tags[b]} in [{'Face','Hair'},{'Face','Beard'}]:
        angles.append(np.degrees(np.arccos(np.clip(normal[a]@normal[b],-1,1))))
        if angles[-1]>45:print(tags[a],tags[b],edge,angles[-1])
report=dict(belt_section_distances_mm=rope().round(2).tolist(),hairline_max_deg=float(max(angles)),
            hairline_off_tangent_10mm=float(np.sin(np.radians(max(angles)))*10))
for mode in ('rest','hang','carry','lift'):
    q=v if mode=='rest' else np.load(work/(mode+'.npz'))['v']*1000
    hem=length(q[outer]-q[inner])
    print(mode,hem.min(),hem.max())
    report[mode]=dict(hem_mm=[float(hem.min()),float(hem.max())])
    if mode!='rest':
        gaps=np.concatenate([length(q[np.array(cap)[[11,12,13,0,1,2]]]-
                             q[np.array(inner)[np.arange(6,17,2)*sg]])
                             for cap,sg in zip(sec['armholes'],[1,-1])])
        report[mode]['deltoid_mm']=gaps.round(3).tolist()
        assert gaps.max()<=(15 if mode=='lift' else 10)
# Sample each supported hem edge every few mm. The trailing back point hangs free.
skin=t[np.isin(tags,['Arm','Jerkin'])]
for mode in ('hang','carry','lift'):
    q=np.load(work/(mode+'.npz'))['v']*1000
    tree=cKDTree(samples(q[skin],48))
    rim=q[np.array(inner)[np.arange(-16,17)]]
    pts=rim[:-1,None]+np.diff(rim,axis=0)[:,None]*np.linspace(0,1,13)[None,:,None]
    gaps=tree.query(pts)[0].max(axis=1)
    # On a lift only the two shoulder arcs lie on the raised arms.
    if mode=='lift':gaps=np.r_[gaps[:10],gaps[-10:]]
    assert gaps.max()<=(15 if mode=='lift' else 10), (mode,gaps)
    report[mode]['supported_edge_max_mm']=float(gaps.max())
print(report)
(P/'review/fit.json').write_text(json.dumps(report,indent=2))

assert max(report['belt_section_distances_mm'])<=3
assert report['hairline_max_deg']<=45 and report['hairline_off_tangent_10mm']<=8
for mode in ('rest','hang','carry','lift'):
    lo,hi=report[mode]['hem_mm']
    assert 8<=lo<=hi<=12
    # The undersurface is sewn directly to the inner edge. Check every hem edge.
    for a,b in zip(inner,inner[1:]+inner[:1]):
        mats={tags[j] for j in edges[tuple(sorted((a,b)))]}
        assert mats=={'Binding','Lining'}
cloth=(t>=2492)&(t<3100)
assert np.all(cloth.all(1)==cloth.any(1))
