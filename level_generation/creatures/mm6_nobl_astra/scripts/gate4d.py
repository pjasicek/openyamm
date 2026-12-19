"""Audit the two replacement patches and prove the other corners and views have not changed."""
from surface4d import *
import csv

def protected(g,level,mask):
    pr=g.json['meshes'][level]['primitives'][1]
    tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return {k:g.accessor(j)[tri[~mask]].tobytes() for k,j in pr['attributes'].items()}

def compare(g,level):
    near=np.load(folder/f'nearest{level}.npz')
    f=np.load(folder/f'patch{level}.npy') if level<3 else previous(level)['faces']
    old=active(previous(level)['faces'])
    current=active(f)
    assert protected(g,level,current)==protected(prior,level,old)
    info={}
    for name,file,sel in [('b',base,face[near['centres'][:,3].astype(int)]),('c',prior,old),('d',g,current)]:
        pts,coords=corners(file,level)
        hit=near['c' if level==3 and name=='d' else name]
        if name=='b':hit=hit[sel]
        if name=='d':assert np.array_equal(pts[sel],v[f[face&(f[:,0]>=0)]])
        a=describe(level,pts[sel],coords[sel],hit,bary(10))
        info['4'+name]=a
        print(level,name,round(a['worst'],2),round(a['p95'],2),flush=True)
    if level<3:
        b,c,d=info.values()
        assert c['worst']>b['worst'] and c['p95']>1.2*b['p95']
        assert d['worst']<=b['worst'] and d['p95']<=1.2*b['p95']
        assert max(c['landmark_mm'].values())>1.5*level
        assert max(d['landmark_mm'].values())<=1.5*level
    else:assert info['4c']==info['4d']
    return info

previous_receipt=results/'identity.json'
last_export=json.loads(previous_receipt.read_text())['export'] if previous_receipt.exists() else None
path=folder/actor
g=Glb(path)
identity_receipt=identity(path,True)
surface={i:compare(g,i) for i in [1,2,3]}
(results/'surface.json').write_text(json.dumps(surface,indent=2))
poses=np.load(work/'poses.npz')
stats=dict(clips=Counter(poses['clips'].tolist()),samples=len(poses['times']),levels={})
assert len(stats['clips'])==11 and stats['samples']==385
for i in [1,2]:
    level=check(g,i,poses,True,folder,results)
    assert level['triangles']<=[0,3850,1520][i]
    stats['levels'][i]=level
    mesh=np.load(folder/f"mesh{level['triangles']}.npz")
    means=evaluate(mesh['faces'],mesh['uv'].astype('f').astype(float),i,n=32)
    assert len(means)==23
    for key in ['linear_Y_error','sRGB_error']:
        level[key+'_1024']=max(m[key] for m in means.values())
        assert level[key+'_1024']<.03
    identity_receipt[f'unchanged_head_triangles_lod{i}']=int((~active(mesh['faces'])).sum())
(results/'gates.json').write_text(json.dumps(stats,indent=2))
(results/'identity.json').write_text(json.dumps(identity_receipt,indent=2))
if '--publish' in sys.argv:
    with (folder/'audit/scores.tsv').open() as stream:table=list(csv.DictReader(stream,delimiter='\t'))
    assert [row['lod'] for row in table]==['1','2','3']
    outlines=json.loads((results/'poses.json').read_text())['outline_pct']
    for row,cap in zip(table,[2,4,5]):
        assert float(row['outline_pct'])<=cap and max(outlines[row['lod']])<=cap
    shutil.copyfile(folder/'audit/scores.tsv',results/'scores.tsv')
    destination=P/'export'/actor
    assert hashlib.sha256(destination.read_bytes()).hexdigest() in {
        last_export,identity_receipt['export'],identity_receipt['source']}
    shutil.copyfile(path,destination)
    assert destination.read_bytes()==path.read_bytes()
