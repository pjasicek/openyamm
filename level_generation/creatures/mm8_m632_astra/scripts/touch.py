import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
groups=dict(Head='Face Hair Ear Temple Horn Helm Comb Rim Boss Brow Guard Moustache Socket Nose Eye Lip Mouth Nostril Cheek Lid Iris Pupil Spark',
    Beard='Beard',Braid='Plait Tie Tail',Plate='Bark Spike Yoke',Chest='Hauberk Belt BeltStud Buckle Ring Pin',
    Arms='BicepsL BicepsR BracerL BracerR RimL RimR StudL StudR Sleeve',
    Hands='DigitL DigitR PalmL PalmR',Apron='Apron Scales Mantle',Leg='LegL LegR MailCuff ShaftL ShaftR BootL BootR SoleL SoleR',
    Weapon='Stock Butt Rail String Limb Ferrule Point Flight Quarrel Nock')
groups.update(Cuff='BracerR BracerL RimR RimL StudL StudR', L='DigitL PalmL BracerL RimL StudL BicepsL',
              R='DigitR PalmR BracerR RimR StudR BicepsR',Sleeve='Sleeve',Spikes='Spike')
checks=['Head Plate','Head Weapon','Head Arms','Head Hands','Head Chest','Beard Chest','Beard Arms','Beard Hands','Beard Plate','Beard Weapon',
    'Weapon Plate','Weapon Arms','Weapon Hands','Weapon Chest','Weapon Leg','Weapon Apron','Braid Plate','Apron Leg','Hands Chest','Hands Leg','Arms Leg','Cuff Chest','Cuff Apron','Hands Apron','L R','Braid Leg','Beard Leg','Sleeve Spikes']
groups.update(Ring='Ring Buckle',Butt='Butt',Rest='Stock Butt',Cheek='Face Temple Hair Beard Moustache',Stroke='PalmL DigitL')
fn=names[F[:,0]]
tris={k:np.flatnonzero(np.isin(fn,l.split())) for k,l in groups.items()}
ix={k:np.unique(F[t],return_inverse=True) for k,t in tris.items()}
def distance(v,trees,l,r):
    a=ix[l][0]
    return min(trees[r].find_nearest(pt)[3] for pt in v[a].tolist())
def arm_gap(v,t):
    # The upper arm joins the hauberk under the sleeve. Start at the elbow blend.
    arm=F[tris['L']]
    owner=np.array(bones)[J[np.arange(len(J)),W.argmax(1)]]
    arm=arm[(owner[arm]!='B_L_UpperArm').any(1)]
    body=F[np.isin(fn,'Hauberk Belt BeltStud Buckle Ring Pin Neck Yoke'.split())]
    def tree(f):
        ids,poly=np.unique(f,return_inverse=True)
        return BVHTree.FromPolygons(v[ids].tolist(),poly.reshape(-1,3).tolist(),all_triangles=True)
    torso=tree(body)
    for a,b in tree(arm).overlap(torso):
        raise AssertionError((t,names[arm[a,0]],names[body[b,0]]))
    gap['Left forearm to torso'].append((min(torso.find_nearest(pt)[3] for pt in v[np.unique(arm)].tolist()),t))

def inspect(v,t,turn):
    trees={}
    for pair in (checks[:10]+['Braid Plate'] if any(turn) else checks+(['Apron Ring'] if c in ('Walking','Walk2','Running','Sprint') else [])):
        l,r=pair.split()
        for k in l,r:
            if k not in trees:
                ind,poly=ix[k]
                trees[k]=BVHTree.FromPolygons(v[ind].tolist(),poly.reshape(-1,3).tolist(),all_triangles=True)
        for i,j in trees[l].overlap(trees[r]):
            p,q=fn[tris[l][i]],fn[tris[r][j]]
            if p=='Stock' and q.startswith(('Digit','Palm')):
                handcontact[q[-1]].add(float(t))
                continue
            if 'where' in args and not log[p+'/'+q]:
                hit=F[tris[l][i]]
                print('first at %.3f'%t,p,q,'face xyz',v[hit].round().astype(int).tolist(),'vertex',hit.tolist(),'second face',F[tris[r][j]].tolist())
            log[p+'/'+q].append((round(float(t),3),turn))
    return trees
args=sys.argv[sys.argv.index('--')+1:]
for c in [s for s in args if s in clips] or clips:
    ts,world=g.world(c)
    gap=defaultdict(list)
    handcontact=defaultdict(set)
    disconnected=[]
    least={}
    log=defaultdict(list);lo=1e5;hi=-1e5
    for i,t in enumerate(ts):
        if 'fast' in args and i%3 or 'partial' in args and i%4:continue
        for turn in [(0,0)]+(corners if ('fast' not in args or 'sample' in args) and 'base' not in args and c not in ('Dead','Death') else []):
            v=sample(world,i,turn)
            trees=inspect(v,t,turn)
            if c=='Attack':
                for side in 'RL':
                    # Use all of the cuff and hand plus bare forearm below the elbow.
                    # Select by skin ownership in bind space. A folded elbow can put the biceps in front of this plane.
                    ind=ix[side][0]
                    owner=np.array(bones)[J[ind,W[ind].argmax(1)]]
                    points=v[ind][owner!='B_'+side+'_UpperArm']
                    d,j,hit=min((h[3],j,h) for j,pt in enumerate(points.tolist()) for h in [trees['Head'].find_nearest(pt)])
                    if d<least.get(side,(1e5,))[0]:
                        closest=ind[owner!='B_'+side+'_UpperArm'][j]
                        least[side]=(round(d,2),round(float(t),3),turn,str(names[closest]),str(fn[tris['Head'][hit[2]]]),
                                     np.round(points[j]-hit[0],1).tolist())
                    gap[side+' to head '+str(turn)].append((d,t))
            if c=='Attack' and .75<=t<=1.051:
                for k in ('Rest','Cheek'):
                    ind,poly=ix[k]
                    trees[k]=BVHTree.FromPolygons(v[ind].tolist(),poly.reshape(-1,3).tolist(),all_triangles=True)
                gap['Stock to cheek '+str(turn)].append((distance(v,trees,'Rest','Cheek'),t))
            if turn==(0,0):
                if c=='Standing' and i==0:
                    core=v[names=='Beard'][:84].reshape(7,12,3)
                    for z,row in zip((-244,-166,-95),core):
                        print('Beard to chest at rest, row',z,'mm left / centre / right',
                              [round(trees['Chest'].find_nearest(pt)[3],2) for pt in row[5:8].tolist()])
                    facesPerSpike=len(tris['Spikes'])//8
                    roots={j//facesPerSpike for j,k in trees['Spikes'].overlap(trees['Plate'])
                           if fn[tris['Plate'][k]]=='Bark'}
                    print('Spike roots touching plate',len(roots),'of 8, missing',sorted(set(range(8))-roots))
                if not trees['Plate'].overlap(trees['Arms']):
                    disconnected.append(t)
                if c=='Attack' and .75<=t<=1.051:
                    gap['Butt to plate'].append((distance(v,trees,'Butt','Plate'),t))
                if c=='Fidget':arm_gap(v,t)
                if c=='Fidget' and .8<=t<=1.78:
                    hand=v[names=='PalmL']
                    assert len(hand)==127+5*43
                    for part,points in [('Hand',hand),('Thumb',hand[127:170]),('Fingers',hand[170:])]:
                        gap[part+' to beard'].append((min(trees['Beard'].find_nearest(pt)[3] for pt in points.tolist()),t))
                z=v[:,1].min()
                if z<lo:lo=z;low=names[v[:,1].argmin()];at=t
                hi=max(hi,z)
                height=v[:,1].max()
    print(c,'keys',len(ts),'floor %.2f..%.2f %s at %.3f'%(lo,hi,low,at),'height %.1f'%height,flush=True)
    if least:print('Closest forearm and head pairs with offsets',least)
    if disconnected:print('Plate detached',disconnected)
    for s,keys in sorted(handcontact.items()):
        print('  grip',s,len(keys),'touches %.3f..%.3f'%(min(keys),max(keys)))
    for part,data in gap.items():
        print(part,'mm min %.2f at %.3f max %.2f at %.3f'%(*min(data),*max(data)))
    if c=='Dead':print(' '.join('%s=%.1f'%(k,v[names==k,1].min()) for k in 'Rim Comb Horn Plait Tail Spike Bark PalmL PalmR BootL Stock Butt Mantle'.split()))
    print(' '.join('%s %g-%g(%d)%s'%(k,s[0][0],s[-1][0],len(s),'*' if not any(t==(0,0) for _,t in s) else '') for k,s in sorted(log.items())),flush=True)
