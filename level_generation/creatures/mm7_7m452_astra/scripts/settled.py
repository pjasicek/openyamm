"""Regression signatures for the tracks and meshes accepted at A3."""
from actor import *
from hashlib import sha256
import json
signatures={}
for c in body.clips:
    t,w=g.world(c)
    signatures[c+' timing']=sha256(t.tobytes()).hexdigest()
    for n in names:
        # Guard transitions change in all four connected clips. Compare the
        # strike in world space and local finger curls independently.
        if c in ('Walking','Jog','Dead'):
            if n=='HairTip' or ('B_R_Finger' in n and c!='Dead'):continue
        elif c=='Attack' and n=='Sword':pass
        elif 'Finger' in n:
            hand=w[n[:4]+'Hand']
            a=np.linalg.inv(hand)@w[n]
            signatures[c+' '+n]=np.round(a,6).tolist()
            continue
        else:continue
        signatures[c+' '+n]=np.round(w[n],6).tolist()
for tag in ['Belt','Buckle','Hose','Boot','Instep','Sole','Fleece','CuffL','CuffR','StudL','StudR','Doublet','Panels','Hem','PalmL','PalmR']:
    signatures[tag]=sha256(body.V[tagsV==tag].tobytes()).hexdigest()
signatures['billhook']=sha256(B0.read_bytes()).hexdigest()
ref=P/'work/a3_signatures.json'
if not ref.exists():
    assert sha256(G0.read_bytes()).hexdigest()=='6b5a3cbb930281e7f260182ab13de80a962023e84110241001dba07b7d0ff3e1'
    ref.write_text(json.dumps(signatures,separators=(',',':')))
old=json.loads(ref.read_text())
del old['Doublet']  # A4 review replaces the separate binding with a raised hem.
def same(a,b):
    if isinstance(a,str):return a==b
    return np.allclose(a,b,rtol=0,atol=2.1e-6)
different=[n for n in old if not same(old[n],signatures[n])]
print(len(old),len(different),different[:20])
(O/'checks/settled.txt').write_text(f'{len(old)} A3 comparisons checked (world matrices rounded to six places, timing, gear, legs, billhook). Differences {different}\n')
assert not different
