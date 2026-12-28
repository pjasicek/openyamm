from read import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from collections import Counter
import csv
counts=Counter(names[F[:,0]].tolist())
print('Triangle count by part',dict(sorted(counts.items())))
print(len(V),len(F)-np.sum(F[:,0]>=len(V)),len(bow),np.sum(F[:,0]>=len(V)),len(bones),np.count_nonzero(W,axis=1).max())
head=np.isin(names,('Skin','Eye','BrowL','BrowR','MoustacheL','MoustacheR','Rim','Guard','Helm','Horn','HairCap'))
def mask(s):
    return np.isin(names,[n+s for n in ('Bracer','Palm','Digit','Rim','Stud')])
rest=sample(g.world('Standing')[1],0)
for c in clips:
    ts,w=g.world(c)
    begin,end=sample(w,0),sample(w,-1)
    if c=='Death':
        diff=np.max(np.abs(end-sample(g.world('Dead')[1],0)))
        print(c,'to Dead mm',round(diff,4))
    else:
        diff=np.max(np.abs(begin-end))
        print(c,'loop delta mm',round(diff,4))
    assert diff<.01
    if c in ('Attack','Hit','Fidget','Death'):
        diff=np.max(np.abs(begin-rest))
        print('  entry from rest mm',round(diff,4))
    if c in ('Standing','Attack','Hit','Fidget'):
        planted=max(np.ptp(w['B_'+s+'_Foot'][:,:3,3],axis=0).max() for s in ('L' if c=='Attack' else 'RL'))*1000
        print('  plant drift mm',round(planted,3))
        if c=='Attack':
            foot=w['B_R_Foot'][:,:3,3]*1000
            print('  right step (x up forward)',np.ptp(foot,axis=0).round(2), 'brace drift',np.ptp(foot[(ts>=.45)&(ts<=1.41)],axis=0).round(4))
        assert planted<.01
    side={}
    def point(b):return w[b][:,:3,3]*1000
    def bone(b):return w[b][:,:3,:3]
    for s in 'RL':
        k='B_'+s+'_'
        sh,el,ha=[point(k+b) for b in ('UpperArm','Forearm','Hand')]
        def unit(v):return v/np.linalg.norm(v,axis=1)[:,None]
        ax=unit(ha-el)
        angle=np.degrees(np.arccos(np.clip((unit(point(k+'Wrist')-el)*bone(k+'Hand')[:,:,2]).sum(1),-1,1)))
        print(c,s,'whole angle %.2f..%.2f at %.3f'%(angle.min(),angle.max(),ts[angle.argmax()]))
        dev=np.degrees(np.arcsin(np.clip((ax*bone(k+'Hand')[:,:,0]).sum(1),-1,1)))
        wr=bone(k+'ForearmTwist').transpose(0,2,1)@bone(k+'Hand')
        delta=np.degrees(Rotation.from_matrix(wr[2:]@wr[:-2].transpose(0,2,1)).magnitude())
        side[s]=[sh,el,ha,dev,delta]
    allv=[];bend=[]
    for i,t in enumerate(ts):
        v=sample(w,i)
        kn=w['B_R_Finger20'][i,:3,3]*1000
        wrist=point('B_R_Wrist')[i]
        p=v[names=='Scales'].reshape(6,32,3)
        f=p[0]-p[2]
        sl=np.degrees(np.arctan2(f[:,1],abs(f[:,2])))
        bend.append([np.degrees(np.arccos(unit((wrist-point('B_R_Forearm')[i])[None])[0]@unit((kn-wrist)[None])[0])),sl[0],min(sl[10:23]),min(sl)])
        tree=cKDTree(v[head])
        allv.append([np.min(v[:,1])]+[tree.query(v[mask(s)])[0].min() for s in 'RL'])
    print(c,'knuckle angle and skirt slope centre rear all min/max',np.min(bend,0).round(2),np.max(bend,0).round(2))
    print(c,len(ts),'floor and R/L head clearance minima mm',np.min(allv,0).round(2))
    for s,(sh,el,ha,dev,delta) in side.items():
        print(' ',s,'wrist deviation, delta/2 keys %.1f@%.3f %.1f@%.3f, free elbow high %.1f, out %.1f'%(
            max(abs(dev)),ts[np.argmax(abs(dev))],max(delta),ts[delta.argmax()+2],(el-sh)[:,1].max(),((el-sh)[:,0]*(1 if s=='L' else -1)).min()))
    if c=='Standing':
        v=sample(w,0)
        h=max(v[:,1])
        for k,d in [('total',h),('hem',np.ptp(v[np.isin(names,('Apron','Mantle','Scales')),0])),('arms',np.ptp(v[names=='Bark',0])),('feet',np.ptp(v[np.isin(names,('BootR','BootL')),0])),('belt',v[names=='Ring',1].mean()),('knees',np.mean([point('B_'+s+'_Calf')[0,1] for s in 'RL']))]:
            print(k,round(d,1),round(100*d/h,2))
    if c=='Attack':
        top=bone('Crossbow')[:,:,2]
        tip=point('Crossbow')+bone('Crossbow')@(np.array([0.,30,411])*float(np.load(P/'work/groups.npz')['fac'])*1000)
        speed=np.linalg.norm(np.diff(tip,axis=0),axis=1)/np.diff(ts)/1000
        with open(review/'line.csv','w') as stream:
            tab=csv.writer(stream)
            tab.writerow(['seconds','off_deg','tip_forward_mm','tip_height_mm','speed_mps','forward_mps','L_elbow_below_mm','R_out_mm','R_clear_mm','L_clear_mm','string_mm','bolt_scale'])
            for i,t in enumerate(ts):
                tab.writerow(np.round([t,np.degrees(np.arccos(np.clip(top[i,2],-1.,1.))),tip[i,2],tip[i,1],speed[i-1] if i else 0,(tip[i,2]-tip[i-1,2])/(ts[i]-ts[i-1])/1000 if i else 0,
                    (side['L'][0]-side['L'][1])[i,1],(side['R'][0]-side['R'][1])[i,0],*allv[i][1:],(point('String')[i]-point('Crossbow')[i])@top[i],np.linalg.norm(bone('Bolt')[i,:,0])],4))
        for k in ('B_Pelvis','B_Spine2','B_R_UpperArm','B_R_Forearm','Crossbow'):
            mat=bone(k)
            speed=np.degrees(Rotation.from_matrix(mat[1:]@mat[:-1].transpose(0,2,1)).magnitude())/np.diff(ts)
            speeds=[]
            for l,h in [(0,1.05),(1.05,1.25),(1.25,1.90)]:
                idx=np.where((ts[1:]>l+1e-5)&(ts[1:]<=h+1e-5))[0]
                i=idx[np.argmax(speed[idx])]
                speeds.append('%.1f@%.3f'%(speed[i],ts[i+1]))
            print(k,'raise shot return deg/s',*speeds)
