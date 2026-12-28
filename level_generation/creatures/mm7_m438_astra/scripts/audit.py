from view import *
from scipy.spatial import cKDTree
import csv
norm=lambda x:np.linalg.norm(x,axis=-1)
select=lambda st:np.isin(parts,st.split('|'))
head=select('Skull|Nasal|Cheek|Mouth|Band|Bare bone|Ears|Teeth|Eye|Orbit')
arms=select('L arm|R arm|Palm|Thumb|Digit1|Digit2|Digit3|Digit4|Stump|Stump splinters')
low=select('L arm')&np.r_[a['POSITION'][:,1]<1.13,np.zeros(len(parts)-n,bool)]|select('Palm|Thumb|Digit1|Digit2|Digit3|Digit4')
club=np.arange(len(parts))>=n
chest=select('Torso|Lesions')&np.r_[a['POSITION'][:,1]<1.45,np.zeros(len(parts)-n,bool)]
limb=select('L arm|R arm')
edge=np.unique(tri[limb[tri].all(1)][:,[[0,1],[1,2],[0,2]]].reshape(-1,2),axis=0)
length=lambda v:norm(v[edge[:,0]]-v[edge[:,1]])
rest=length(a['POSITION'])
corners=[(45,25),(-45,25),(45,-25),(-45,-25)]
stride={'Walking':(1.6091,.5),'Walk2':(1.6091,.5),'Jog':(2.2022,.25),'Running':(2.2022,.25),'Sprint':(3.5625,.205)}
def inspect(label):
    t,m=frames(label)
    print(label,len(t),'keys',round(float(t[-1]),3),'s')
    def xyz(k):return m['B_'+k][:,:3,3]@C.T
    for key in ['Spine2','Head']:
        rot=m['B_'+key]
        angle=np.degrees(np.arctan2(-rot[:,1,2],rot[:,1,1]))
        peaks=np.where((angle[1:-1]>angle[:-2])&(angle[1:-1]>=angle[2:]))[0]+1
        if label=='Fidget':
            if key=='Spine2':
                coughs=peaks
                assert len(coughs)==2 and np.all((angle[coughs]>=35)&(angle[coughs]<=45))
            else:assert np.array_equal(peaks,coughs+2)
        print(key,'pitch range deg',np.round([angle.min(),angle.max()],2),'peaks',peaks,np.round(angle[peaks],2))
    for side in 'LR':
        thigh,knee,foot,toe=[xyz(side+'_'+k) for k in ('Thigh','Calf','Foot','Toe0')]
        ax=unit(foot-thigh)
        pole=knee-thigh
        fore=toe-foot
        fore[:,2]=0
        # The pole lies in the sagittal plane of a planted foot. Project both into the bend plane.
        lateral=unit(np.cross(ax,fore))
        bend=unit(pole-ax*np.sum(ax*pole,1)[:,None])
        error=np.degrees(np.arcsin(np.clip(np.sum(lateral*bend,1),-1,1)))
        if label in stride:
            step,duty=stride[label]
            phase=(t/t[-1]-(.5 if side=='L' else 0)+duty/2)%1
            q=phase<=duty+1e-6
            foot=foot[q].copy()
            foot[:,1]-=phase[q]*step
        elif label in ['Death','Dead']:continue
        elif label=='Attack' and side=='R':
            for i,j in [(0,9),(15,31),(38,52)]:print('R plant',i,j-1,(np.ptp(foot[i:j],0)*1000).round(3))
            foot=foot[15:31]
        print(side,'knee vs foot pole deg max %.4f, plant mm xyz'%np.abs(error).max(),(np.ptp(foot,0)*1000).round(4))
        for i,k in enumerate(error):writer.writerow([label,side,i,round(float(t[i]),5),round(k,6)])
    w=Rotation.from_matrix(m['B_L_Hand'][:,:3,:3])
    frot=Rotation.from_matrix(m['B_L_Forearm'][:,:3,:3])
    rel=frot.inv()*w
    print('wrist bend, relative step, world step deg',np.round(np.degrees([rel.magnitude().max(),
          (rel[1:]*rel[:-1].inv()).magnitude().max(),(w[1:]*w[:-1].inv()).magnitude().max()]),2))
    if label=='Attack':
        tip=np.argmax(b['POSITION'][:,2])+n
        line=np.array([pose(label,i)[0][tip] for i in range(16,21)])
        print('tip 16 to 20 XYZ mm (+Y back)',np.round(line*1000,1))
        assert np.max(np.abs(line[:,0]))<=.08
    home=pose('Standing',0)[0]
    if label in ('Attack','Fidget','Hit','Death'):
        print('endpoints vs standing mm',*[round(norm(pose(label,i)[0]-home).max()*1000,4)
              for i in ([0,-1] if label!='Death' else [0])])
    else:print('seam mm',round(norm(pose(label,0)[0]-pose(label,-1)[0]).max()*1000,5))
    ratio=[];headD=[];hull=[];coords=[];body_floor=[]
    for i in range(len(t)):
        v=pose(label,i)[0]
        ratio.append(length(v)/rest)
        if label in ('Death','Dead'):
            if label=='Death':
                body_floor.append(v[:n,2].min()*1000)
                coords.append([np.min(v[select(k),2])*1000 for k in ['L heel|L toes|L foot','R heel|R toes|R foot',
                    'Seat','Torso','Band|Skull','Thumb|Palm|Digit1|Digit2|Digit3|Digit4','Stump','Club|Elbow|Loose digits|Elbow splinters']])
            continue
        tree=cKDTree(v[head])
        headD.append(tree.query(v[low])[0].min())
        d=[]
        for yaw,pitch in corners:
            R,half=turn(yaw,pitch)
            h=point(label,'B_Head',i);neck=point(label,'B_Neck',i)
            # All skull vertices have one head weight.
            vh=(v[head]-h)@C@R.T@C.T+neck+(h-neck)@C@half.T@C.T
            d.append([cKDTree(v[mask]).query(vh)[0].min()*1000 for mask in [low,arms,club,chest]])
        hull.append(d)
    row,col=np.unravel_index(np.argmax(ratio),np.shape(ratio))
    print('arm edge stretch max %.3f at %d, rest %.1f mm, p99 %.3f'%(np.max(ratio),row,rest[col]*1000,np.percentile(ratio,99)))
    if hull:
        print('Left forearm and fist to head min mm %.1f'%(1000*min(headD)))
        for j,c in enumerate(corners):
            x=np.array(hull)[:,j]
            print('corner',c,'min mm forearm/arms/club/chest',x.min(0).round(1),'keys',x.argmin(0))
    if coords:
        np.savetxt(D/'fall.csv',coords,delimiter=',',fmt='%.3f',header='left foot,right foot,seat,torso,head,hand,stump,club')
        print('floor mm feet/seat/back/head/palm/stump/club',np.round(coords[-1],1))
        print('max air mm',max(body_floor))
        print('dead join mm',norm(pose(label,-1)[0]-pose('Dead',0)[0]).max()*1000)
        print('dead knee heights',xyz('L_Calf')[-1,2],xyz('R_Calf')[-1,2])
        cm=m['Sword'][12:29]@np.r_[np.array([0,-.072,-.002])@C,1.]
        print('flight max deviation from gravity m/s²',np.abs(np.diff(cm[:,:3],2,axis=0)*900+[0,9.81,0]).max())
if __name__=='__main__':
    print(len(bone),'joints, max influences',(weights>0).sum(1).max(),'max sum err',np.abs(weights.sum(1)-1).max())
    mesh=pose('Standing',0)[0]
    with (D/'parts.csv').open('w') as stream:
        writer=csv.writer(stream)
        writer.writerow(['part','vertices','triangles','xmin','ymin','zmin','xmax','ymax','zmax'])
        for k in np.unique(parts):
            ix=parts==k
            writer.writerow([k,ix.sum(),ix[tri].all(1).sum(),*np.round(mesh[ix].min(0),4),*np.round(mesh[ix].max(0),4)])
    with (D/'knees.csv').open('w') as stream:
        writer=csv.writer(stream)
        writer.writerow(['clip','side','key','s','knee vs foot pole degrees'])
        for name in labels:inspect(name)
