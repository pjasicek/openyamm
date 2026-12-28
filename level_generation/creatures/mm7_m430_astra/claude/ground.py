"""The wider hem swings up to 64 mm under the floor while the robe tips over backwards (Death 7-36). Lift the two lowest rear rails of the skirt just
enough, on every key, and nothing else: export/mm7_m430.glb -> work/claude/anim.glb (same bytes except those translation keys of Death)."""
import posed
from posed import *
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
out=P/'work/claude/anim.glb';src=P/'export/mm7_m430.glb';raw=bytearray(src.read_bytes());out.write_bytes(raw)
def channel(g,node):
    a=next(x for x in g.j['animations'] if x['name']=='Death');c=next(c for c in a['channels'] if c['target']['node']==g.name[node] and c['target']['path']=='translation');acc=g.j['accessors'][a['samplers'][c['sampler']]['output']];v=g.j['bufferViews'][acc['bufferView']];assert acc['count']==45,acc
    n=int.from_bytes(raw[12:16],'little');return 20+n+8+v.get('byteOffset',0)+acc.get('byteOffset',0),acc['count']
for it in range(6):
    p=Pose(0,glb=out);t,get=p.clip('Death');k=np.unique(p.f[np.isin(p.m,['Skirt','Under'])]);rear=np.zeros(len(p.v));front=rear.copy();iS=[p.names.index(n) for n in ('Skirt00','Skirt10','Skirt01','Skirt11')]
    for q,dst in ((iS[:2],front),(iS[2:],rear)):
        for i in range(4):dst+=np.where(np.isin(p.j[:,i],q),p.w[:,i],0)
    V=[get(i)[k,2] for i in range(len(t))];R=p.W['B_Pelvis'][:,:3,:3];print(it,'lowest hem point mm',round(min(v.min() for v in V)*1000,1))
    if min(v.min() for v in V)>-.002:break
    for share,nodes in ((front[k],('Skirt00','Skirt10','Skirt20')),(rear[k],('Skirt01','Skirt11','Skirt21'))):
        need=np.array([np.maximum(0,(.0005-v)[share>=.5]/share[share>=.5]).max() for v in V]);need[0]=0;need=np.maximum(gaussian_filter1d(need,1.),need if it>1 else 0);need[0]=0
        for node,part in zip(nodes,(1.,.7,.2)):
            o,c=channel(p.g,node);a=np.frombuffer(bytes(raw[o:o+c*12]),'<f4').reshape(-1,3).copy();a+=np.einsum('tji,j->ti',R,[0,1.,0])*(need*part)[:,None];raw[o:o+c*12]=a.astype('<f4').tobytes()
    out.write_bytes(raw)
b=src.read_bytes();print('bytes changed',sum(x!=y for x,y in zip(b,raw)),'of',len(b))
