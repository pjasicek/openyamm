"""work/before_claude/mm7_m430_dagger_astra.glb -> work/claude/mm7_m430_dagger_astra.glb, and the labelled one of export/ -> work/claude/dagger_labels.glb (for the probes): blade a third wider, as in the sprite (74 mm at the guard, was 56). Everything else stays byte for byte."""
import json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
def run(src,dst):
    raw=bytearray((P/src).read_bytes());n=int.from_bytes(raw[12:16],'little');j=json.loads(raw[20:20+n]);o=28+n;WIDE=1.30
    def view(i):a=j['accessors'][i];w=j['bufferViews'][a['bufferView']];assert 'byteStride' not in w;return np.frombuffer(raw,'<f4',a['count']*3,o+w.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    p=j['meshes'][0]['primitives'][0]['attributes'];v,q=view(p['POSITION']).copy(),view(p['NORMAL']).copy();k=np.load(P/'work/Knife0.npz');b=k['v'][np.unique(k['f'][k['m']=='Blade'])];top=b[:,2].max();print('blade',b.min(0),b.max(0))
    for g in range(len(j['meshes'])):
        for pr in j['meshes'][g]['primitives']:
            a=pr['attributes'];v,q=view(a['POSITION']).copy(),view(a['NORMAL']).copy();h=(v[:,1]<top+1e-4)&(abs(v[:,0])<b[:,0].max()+1e-4);v[h,0]*=WIDE;q[h,0]/=WIDE;q/=np.linalg.norm(q,axis=1)[:,None]
            for i,x in ((a['POSITION'],v),(a['NORMAL'],q)):
                c=j['accessors'][i];w=j['bufferViews'][c['bufferView']];s=o+w.get('byteOffset',0)+c.get('byteOffset',0);raw[s:s+x.size*4]=x.astype('<f4').tobytes()
                if 'min' in c:c['min'],c['max']=v.astype('f4').min(0).tolist(),v.astype('f4').max(0).tolist()
    t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4);body=bytes(raw[20+n:]);(P/dst).write_bytes(bytes(raw[:8])+(20+len(t)+len(body)).to_bytes(4,'little')+len(t).to_bytes(4,'little')+b'JSON'+t+body);print('levels',len(j['meshes']))
run('work/before_claude/mm7_m430_dagger_astra.glb','work/claude/mm7_m430_dagger_astra.glb');run('export/mm7_m430_dagger_astra.glb','work/claude/dagger_labels.glb')
