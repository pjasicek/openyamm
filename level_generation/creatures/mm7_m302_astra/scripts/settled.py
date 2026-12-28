"""Check settled inputs across Review 3 using hashes recorded before the head unwrap."""
from layout import *
from bake import labels
from palettes import swatches
import hashlib
def sha(data):
    return hashlib.sha256(data).hexdigest()
def fingerprints():
    g=Glb(P/'ready/mm7_m302.glb')
    # Compare each block in the original ACT order for the B hash. seal.py checks the row assignment.
    pairs=[m['extras']['openyamm_region_ramps'] for m in g.d['materials']]
    original=[pairs[start+i] for start in range(0,len(pairs),9) for i in np.argsort(list(swatches))]
    hashes={'tracks':sha(b''.join(g.acc(q[i]).tobytes() for a in g.d['animations'] for q in a['samplers'] for i in ['input','output'])),
            'rig':sha(json.dumps([g.d['skins'],g.d['nodes'],g.d['animations']],sort_keys=True).encode()),
            'ramps':sha(json.dumps(original,sort_keys=True).encode())}
    # Remove UV duplicates to compare the exported geometry after repacking the head.
    body,head=g.d['meshes'][0]['primitives']
    hashes['body_uv']=sha(g.acc(body['attributes']['TEXCOORD_0']).tobytes())
    ids,first=np.unique(np.load(W/'indices.npy'),return_index=True)
    assert np.array_equal(ids,np.arange(len(tags)))
    fixed=~(np.char.startswith(tags,'Rdigit')|np.isin(tags,'Rpalm edge Rcuff Lcuff burn beard nape cap brow'.split()))
    for key in ('POSITION','JOINTS_0','WEIGHTS_0'):
        data=np.vstack([g.acc(p['attributes'][key]) for p in (body,head)])
        hashes['fixed_'+key]=sha(data[first[fixed]].tobytes())
    for path in [U/'body.npz',*sorted(U.glob('far*.npz')),*sorted((P/'ready').glob('*.yml')),P/'ready/actors_rows.patch',P/'ready/mm7_m302_club.glb']:
        hashes[path.name]=sha(path.read_bytes())
    # Compare only occupied texels. The nearest island in a gutter can change.
    b=np.load(W/'tmp/body_bake.npz')
    q=np.load(U/'body.npz')
    keep=~np.isin(labels[q['f'][b['face'],0]],'edge Larmhole Rarmhole Rcuff Lcuff Rhand Rrivets Lrivets stud'.split())
    idx=tuple(b['idx'][:,keep])
    for key in ['base','normal','mask','orm']:
        hashes['body_'+key]=sha(np.asarray(Image.open(T/f'body_{key}.png'))[idx].tobytes())
    return hashes
if __name__=='__main__':
    expected=json.loads((P/'scripts/settled.json').read_text())
    actual=fingerprints()
    for key,h in actual.items():print(key,h,'OK' if expected[key]==h else 'CHANGED')
    assert expected==actual
