from study import *
import audit,verify
out=P/'review/s4'
def poses(name):
    return np.concatenate([np.load(W/f's4/{name}_actual.npy'),np.load(W/f'{name}_prop.npy')],axis=1)
verify.actual=poses
audit.obj=poses
assert not hits(np.load(W/'s4/bound.npz')['v']*1000,T).size
contacts={k:audit.audit(k,False) for k in roles}
(out/'contacts.json').write_text(json.dumps(contacts,indent=2))
assert not any(contacts.values())
report={k:verify.measure(k) for k in roles}
(out/'motion.json').write_text(json.dumps(report,indent=2))
