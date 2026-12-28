"""Which clips of clay.glb still hold the bytes of the candidate before the Claude round: same channels, same accessor bytes."""
import sys;from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from fk import G
a,b=G('',str(P/'work/before_claude/mm7_m430.glb')),G('',str(P/'work/claude/clay.glb'))
def tr(g,k):
    q=next(x for x in g.j['animations'] if x['name']==k);return {(g.j['nodes'][c['target']['node']]['name'],c['target']['path']):(g.acc(q['samplers'][c['sampler']]['input']).tobytes(),g.acc(q['samplers'][c['sampler']]['output']).tobytes()) for c in q['channels']}
print('joints',[n['name'] for n in a.j['nodes'][:85]]==[n['name'] for n in b.j['nodes'][:85]])
for x in a.j['animations']:
    k=x['name'];u,v=tr(a,k),tr(b,k);d=lambda t:np.frombuffer(next(iter(t.values()))[0],'<f4')[-1];print(k,'same bytes' if u==v else 'changed','length %.4f -> %.4f'%(d(u),d(v)))
