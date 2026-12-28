"""Visible landmarks, kinematics and grip. Ranges are over every stored sample."""
from boards import *
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
def length(x):return np.linalg.norm(np.diff(x,axis=0),axis=1).sum()
# 1450x364 reduction of lead_native/stand.png. y crown 12, sole 362.
# Front and rear use the club arm, side sees that same arm. Infer occluded joints under the leather.
refs=[
 (100,66,231,[(90,76),(63,124),(44,167)],[(109,194),(90,281),(84,334)],174),
 (98,337,471,[(354,76),(312,127),(339,171)],[(368,195),(352,276),(342,336)],175),
 (103,616,709,[(662,78),(632,130),(684,174)],[(644,196),(683,277),(641,334)],175),
 (101,955,1066,[(1033,76),(1042,125),(1090,170)],[(1000,195),(1046,279),(1013,334)],174),
 (100,1216,1391,[(1342,76),(1382,117),(1404,162)],[(1324,196),(1358,276),(1359,335)],176)]
with (OUT/'proportions.csv').open('w') as stream:
    print('angle,source,head_pct,shoulder_pct,arm_pct,leg_pct,belt_pct,knee_pct,club_pct',file=stream)
    for i,(chin,l,r,arm,leg,belt) in enumerate(refs):
        def row(name,values,height):
            print(45*i,name,*[f'{100*x/height:.1f}' if x is not None else '' for x in values],sep=',',file=stream)
        row('sprite',[chin-12,r-l,length(arm),length(leg),362-belt,362-leg[1][1],length([(304,195),(568,107)]) if i==1 else None],350)
        for label,model in zip(labels,models):
            v=model.pose('Standing',0)[0];b=v[:model.count];height=np.ptp(b[:,1])
            t,W,M=model.world('Standing')
            pos=lambda k:W['B_'+k][0,:3,3]
            a=np.radians(45*i)
            basis=np.array([[np.cos(a),0,np.sin(a)],[0,1,0]]).T
            L=lambda seq:length(np.array([pos('R_'+k) for k in seq])@basis)
            shoulders=np.array([k.endswith(('UpperArm','UpperArmTwist','Clavicle','Spine2','Spine1')) for k in model.owner])
            shoulders&=np.abs(v[:,1]-(pos('L_UpperArm')[1]+pos('R_UpperArm')[1])/2)<.073
            if model.new:shoulders[:model.count]&=np.isin(model.parts,['ArmR','ArmL','Barrel'])
            head=np.isin(model.owner,['B_Head','Jaw'])
            q=v[model.count:]
            h=np.ptp(v[head,1])
            beltY=(pos('Pelvis')[1]+.055 if model.new else pos('Spine')[1])
            row(label,[h,np.ptp((v[shoulders]@basis)[:,0]),L(['UpperArm','Forearm','Hand']),L(['Thigh','Calf','Foot']),
                beltY-b[:,1].min(),pos('R_Calf')[1]-b[:,1].min(),
                np.linalg.norm((q[np.linalg.norm(q-q.mean(0),axis=1).argmax()]-q)@basis,axis=1).max()],height)
with (OUT/'parts.csv').open('w') as stream:
    print('mesh,part,triangles',file=stream)
    for name in ['M440','Club']:
        d=np.load(P/f'work/{name}.npz')
        keys,cnt=np.unique(d['parts'][d['f'][:,0]],return_counts=True)
        for k,n in zip(keys,cnt):print(name,k,n,sep=',',file=stream)
        assert sum(cnt)==len(d['f'])
w=(OUT/'physical.txt').open('w')
def note(*args):print(*args,file=w)
note('Bones',len(m.names),'influences',int(np.count_nonzero(m.w,axis=1).max()),'masses sum max error',np.abs(m.w.sum(1)-1).max())
ref=m.pose('Standing',0)[0]
f=m.f[m.f.max(axis=1)<m.count]
edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
e=edges[np.array([a.startswith('Arm') for a in m.parts[edges[:,0]]])]
base=np.linalg.norm(m.v[e[:,0]]-m.v[e[:,1]],axis=1)
legs=[np.char.startswith(m.parts,s) for s in ('LegR','LegL')]
grip=np.char.startswith(m.parts,'DigitR')|(m.parts=='PalmR')
strides={'Walking':1.654336,'Running':2.37,'Jog':2.7509,'Sprint':3.5983}
note('Soles over flat support intervals after subtracting travel. Knee yaw from hinge vs foot. Distances mm.')
for c in clips:
    t,W,M=m.world(c)
    Q=lambda k:W['B_'+k][:,:3,3]
    change=lambda k:Rotation.from_matrix(W[k][:,:3,:3])
    rot=change('B_R_Hand')
    jump=np.degrees((rot[1:]*rot[:-1].inv()).magnitude())
    n=W['Club'][:,:3,2]
    bend=np.rad2deg(np.arcsin((-W['B_R_Forearm'][:,:3,1]*n).sum(1).clip(-1,1)))
    note(c,'duration %.6f'%t[-1],'wrist max %.2f step %.2f'%(abs(bend).max(),jump.max()))
    ratios=[];low=[];grips=[];stance=[]
    for i in range(len(t)):
        v=m.pose(c,i)[0]
        if i==0:begin=v
        low.append(v[:,1].min())
        ratios.append(np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/base)
        grips.append((v[:m.count][grip]-W['Club'][i,:3,3])@W['Club'][i,:3,:3])
        stance.append([v[:m.count][m.parts=='Foot'+s,1].min() for s in 'RL'])
    note('  floor %.3f  shoulder/arm edge ratio p99 %.3f max %.3f at %.3f  seam %.3f'%(
         min(low)*1000,np.percentile(ratios,99),np.max(ratios),t[np.argmax(np.max(ratios,axis=1))],np.linalg.norm(v-begin,axis=1).max()*1000))
    if c=='Death':last=v
    if c=='Dead':note('  Death to Dead seam mm',np.linalg.norm(last-v,axis=1).max()*1000)
    if c in ['Hit','Attack','Fidget']:note('  starts and ends vs standing mm',np.round([np.linalg.norm(x-ref,axis=1).max()*1000 for x in [begin,v]],4))
    grips=np.array(grips)
    note('  grip deformation %.4f mm'%(np.linalg.norm(grips-grips[0],axis=2).max()*1000))
    if c=='Standing':
        for k in np.unique(m.parts[grip]):
            q=grips[0,m.parts[grip]==k]
            a=grips[0][np.searchsorted(np.flatnonzero(grip),f[(m.parts[f]==k).all(1)])][:,:,:2]
            if len(a)==0: continue
            d=np.roll(a,1,axis=1)-a
            s=(-(a*d).sum(2)/np.maximum((d*d).sum(2),1e-12)).clip(0,1)
            chord=np.linalg.norm(a+s[:,:,None]*d,axis=2).min()
            note('  ',k,'edge radius min %.2f, handle radius 28, axial range %.1f..%.1f'%tuple(np.array([chord,q[:,2].min(),q[:,2].max()])*1000))
    for j,s in enumerate('RL'):
        phase=(t/t[-1]+.5*j)%1
        if c in strides:
            period=.564 if c=='Walking' else .232 if c=='Sprint' else .283
            use=phase<period
        else:use=np.array(stance)[:,j]<1e-5
        if c in ['Death','Dead']:continue
        pos=Q(s+'_Foot').copy();pos[:,2]+=phase*strides.get(c,0)
        u=W['B_'+s+'_Calf'][:,:3,0]
        foot=W['B_'+s+'_Foot'][:,:3,2]
        diff=np.degrees(np.arctan2(-u[:,2],u[:,0])-np.arctan2(foot[:,0],foot[:,2]))
        runs=np.split(np.flatnonzero(use),np.flatnonzero(np.diff(np.flatnonzero(use))>1)+1)
        if c in strides:runs=[np.flatnonzero(use)]
        note('  %s support %d keys, drift %.4f mm, knee yaw %.2f..%.2f deg'%(
            s,use.sum(),max(np.linalg.norm(np.ptp(pos[r],axis=0)) for r in runs)*1000,diff[use].min(),diff[use].max()))
    if c=='Attack':
        note('  knee height peak %.3f, free elbow high relative to shoulder %.4f'%(Q('L_Calf')[:,1].max(),(Q('L_Forearm')-Q('L_UpperArm'))[:,1].max()))
        for k in ['B_Pelvis','B_Spine2','B_R_UpperArm','B_R_Forearm','Club']:
            r=change(k);vel=np.degrees((r[1:]*r[:-1].inv()).magnitude())/np.diff(t)
            note('  %s peak %.1f deg/s at %.4f'%(k,vel.max(),t[vel.argmax()+1]))
m.grid={'Attack':[.954,.955,.956]}
m.world.cache_clear()
M=m.world('Attack')[1]['Club']
tip=M[:,:3,3]+1.022*M[:,:3,2]
v=(tip[2]-tip[0])/.002
note('At .955 s cap xyz (x left, y up, z forward)',tip[1].round(5),'velocity',v.round(3),'speed %.3f'%np.linalg.norm(v),'angle to forward %.3f'%np.degrees(np.arccos(M[1,2,2])))
w.close()
