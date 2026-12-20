"""Stage 2 motion checks at 60 Hz with the surviving vertices, thigh faces and lining rows."""
from study import *
from sets5 import D,out,posed
import verify,motion
a=np.load(D/'mesh_safe.npz')
src=a['src_index']
t=src[a['faces']]
assert not hits(np.load(D/'mesh_in.npz')['verts']*1000,t).size
assert np.isin(s['hands'],src).all()
stage6='s6' in sys.argv
if stage6:
    out=P/'review/s6'
    fit=np.load(W/'s5b/motion.npz')
    verify.data=dict(verify.data,AttackX=fit['pos']*.001,AttackR=fit['rot'])
    def posed(role):return np.load(W/f's6/{role}_actual.npy',mmap_mode='r')
def actual(role):
    if stage6 and role=='Attack':
        return np.concatenate([posed(role),np.load(W/'s6/samples.npz')['prop']],axis=1)
    return np.concatenate([posed(role),np.load(W/f'{role}_prop.npy')],axis=1)
verify.actual=actual
verify.out=out
plates=verify.plates
def retained_plates():
    for k,j in plates():
        if stage6 and k.endswith('Forearm'):
            j=np.union1d(j,s['arms'][int(k.startswith('R'))][10])
        yield k,np.intersect1d(j,src)
verify.plates=retained_plates
# gap() takes two equal-sized arrays. Repeating a retained point leaves the minimum unchanged.
for j,(ids,f) in enumerate(motion.sections):
    retained=[np.intersect1d(i,src) for i in ids]
    assert all(len(u)>0 for u in retained)
    rows=np.stack([np.resize(u,ids.shape[1]) for u in retained])
    leg=sum([row for d,row in s['legs'][j].items() if int(d)<=661],[])+s['hiprows'][-1]
    motion.sections[j]=(rows,t[np.isin(t,leg).all(1)])
verify.gap=motion.gap
report={role:verify.measure(role) for role in roles}
for tag in ('Dome','Crest'):
    ids=np.unique(T[tags==tag])
    for role in roles:
        pts=posed(role)
        assert np.allclose(pts[:,ids,2].max(1),pts[:,np.intersect1d(ids,src),2].max(1),rtol=0,atol=.001)
(out/'motion.json').write_text(json.dumps(report,indent=2))
