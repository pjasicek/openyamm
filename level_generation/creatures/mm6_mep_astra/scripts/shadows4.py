"""House signed-distance test for all ten colour/caster combinations, repeated in each switch pose."""
from inputs import *
sys.path.insert(0,str(P.parent/'audit_mm678_20261111/lod_audit'))
from lod_static import surface_samples,signed_outside
cases=[('Standing',0),('Walking',.23),('Jog',.28),('Attack',.45),('Attack',.89),('Cast',.80),
       ('Hit',.2),('Death',.5),('Dead',0)]
def levels(path):
    g=Glb(path)
    node,=[n for n in g.json['nodes'] if 'mesh' in n]
    models=[]
    for i,mesh in enumerate(g.json['meshes']):
        mesh['name']='Mep'
        node['mesh']=i
        models.append(Model(g))
    return models

def pose(model,world):
    vs=[];fs=[];offset=0
    for v,f in model.skinned_positions(world):
        vs.append(v)
        fs.append(f+offset)
        offset+=len(v)
    return np.vstack(vs),np.vstack(fs)

a=levels(P/'export/mm6_mep.glb')
result={}
for k,t in cases+[('Bind',0)]:
    frame=a[0].world({} if k=='Bind' else a[0].sample(k,t))
    meshes=[pose(m,frame) for m in a]
    pairs=result[k+str(t)]={}
    rng=np.random.default_rng(1)
    for j in range(4):
        points=surface_samples(*meshes[4+j],6000,rng)
        for i in range(j+1):
            d=103.127492*signed_outside(points,*meshes[i])
            pairs[f's{j}c{i}']=dict(out1_pct=round(float((d>1).mean()*100),3),
                out2_pct=round(float((d>2).mean()*100),3),p99=round(float(np.percentile(d,99)),3))
    print(k,t,max((entry['out1_pct'],key) for key,entry in pairs.items()),flush=True)
(P/'review/s4/shadows.json').write_text(json.dumps(result,indent=2))
