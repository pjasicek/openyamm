"""Blender BVH narrow phase at all exported keys, including the four live gaze extremes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from view import Model,new,OUT,np,share
from mathutils.bvhtree import BVHTree
from collections import defaultdict
m=Model(new,textures=False)
part=np.append(m.parts,np.repeat('Club',len(m.v)-m.count))
names=m.owner
groups={}
def group(key,mask):
    faces=m.f[mask[m.f].all(1)]
    idx,f=np.unique(faces.ravel(),return_inverse=True)
    assert len(idx)>0,key
    groups[key]=(idx,f.reshape(-1,3).tolist())
def tree(key,V):
    idx,faces=groups[key]
    return BVHTree.FromPolygons(V[idx].tolist(),faces,all_triangles=True)
def begins(arr,*args):return np.array([s.startswith(args) for s in arr])
head=np.isin(names,['B_Head','Jaw'])
group('head',head)
group('horns',part=='Horn')
group('hump',part=='Barrel')
group('gear',np.isin(part,['Spurs','Sockets','Harness','Rivets']))
group('torso',begins(part,'Barrel','Belt','Buckle','Mail','Edge','Apron','Harness','Spurs','Nape','Leg','Shin','Greave','Foot','Toes','Sockets','Prong','Rivets'))
for side in ('R','L'):
    hand=begins(part,'Digit'+side,'Palm'+side)
    fore=begins(names,'B_'+side+'_Forearm')
    group(side,hand)
    group('arm'+side,fore)
    group('all'+side,fore|hand|begins(names,'B_'+side+'_UpperArm'))
group('upperR',begins(names,'B_R_UpperArm'))
group('club',part=='Club')
group('spikes',(part=='Club')&(m.v[:,2]>.385))
group('heelR',part=='FootR')
group('heelL',part=='FootL')
group('mail',part=='Mail')
group('back',part=='Barrel')
group('mailcloth',np.isin(part,['Edge','Mail']))
group('rag',part=='Apron')
group('thighs',begins(part,'Leg'))
group('chest',part=='Barrel')
group('grip',begins(part,'PalmR','DigitR'))
pairs=[(k,'torso') for k in ('R','L','armR','armL','club')]
pairs+=[('club','upperR'),('club','armR'),('club','allL'),('spikes','R'),('allL','allR')]
tests=['allL','allR','club','gear']
out=open(OUT/'contact.txt','w')
def say(*args):print(*args,file=out,flush=True)
say('Mesh intersections at all exported keys. Zero entries omitted. Grip vs handle included. Anatomical joins excluded.')
say('Heights in mm. Hat and face against both arms, weapon and harness. Horns also against bare hump.')
for clip in [a['name'] for a in m.g.j['animations']]:
    t,W,M=m.world(clip)
    hits=defaultdict(list)
    worst=defaultdict(lambda:(0,0))
    angles=[(0,0)]
    if clip not in ('Death','Dead'):angles.extend([(a,b) for a in [-25,25] for b in [-15,15]])
    def cross(a,b,suffix=''):
        pairs=trees[a].overlap(trees[b])
        if pairs:
            names=groups[b]
            keys=','.join(sorted(set(part[names[0][names[1][r][0]]] for _,r in pairs)))
            other,faces=groups[a]
            where=','.join(sorted(set(part[other[faces[r][0]]] for r,_ in pairs)))
            hits[a+' '+where+' vs '+b+' '+keys+suffix].append(i)
            if a in ('rag','mailcloth','grip'):
                for j in set(other[v] for r,_ in pairs for v in faces[r]):
                    q,norm,face,dist=trees[b].find_nearest(V[j])
                    if np.dot(norm,np.array(q)-V[j])>0:
                        worst[a]=max(worst[a],(round(1000*dist,2),round(float(t[i]),4),str((m.v[j]*1000).round().astype(int))))
    bend=np.degrees(np.arccos((-W['B_R_Forearm'][:,:3,1]*-W['B_R_Hand'][:,:3,1]).sum(1).clip(-1,1)))
    mins=[]
    for i in range(len(t)):
        V=m.pose(clip,i)[0]
        trees={k:tree(k,V) for k in ['torso','hump','gear','allR','allL','club','spikes','armR','armL','upperR','R','L']}
        for a,b in pairs:cross(a,b)
        trees['grip']=trees['R']
        cross('grip','club')
        for k in ['thighs','mailcloth','rag']:trees[k]=tree(k,V)
        cross('rag','thighs')
        cross('mailcloth','thighs')
        mins.append([V[groups[k][0],1].min()*1000 for k in ('heelR','heelL','club','spikes','R','L','mail','back','head')])
        h=W['B_Head'][i,:3,3];n=W['B_Neck'][i,:3,3]
        for a,b in angles:
            V2=m.pose(clip,i,(a,b))[0] if a or b else V
            # Shoulder, back and vest also include a fraction of neck weight.
            for k in ('gear','hump','allR','allL'):trees[k]=tree(k,V2)
            trees['head']=tree('head',V2)
            trees['horns']=tree('horns',V2)
            for k in tests:cross('head',k,f' gaze {a}/{b}')
            cross('horns','hump',f' gaze {a}/{b}')
    say(clip,len(t),'keys',len(t)*len(angles),'gazes, max wrist %.1f at %.3f'%(bend.max(),t[bend.argmax()]))
    say('min Rheel Lheel club spikes R L mail back head',np.round(np.min(mins,0),1))
    if clip in ('Death','Attack'):
        for i in (range(32,len(t),4) if clip=='Death' else range(52,70)):say('  %.3f'%t[i],np.round(mins[i],1))
    for k,F in hits.items():say(' ',k,len(F),'frames %.3f-%.3f'%(t[min(F)],t[max(F)]))
    for k,(depth,sec,pos) in worst.items():say(' ',k,'crossed face vertex depth mm',depth,'at',sec,'bind',pos)
out.close()
