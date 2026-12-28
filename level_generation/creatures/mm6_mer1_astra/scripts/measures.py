"""Additional per-frame tests in mm on the evaluated GLB."""
from probe import *
from boards import board,pic
import csv
from scipy.spatial import cKDTree
corners=[(25,12),(25,-12),(-25,12),(-25,-12)]
def look(M,yaw,pitch):
    m=M.copy()
    half=Rot.from_rotvec(.5*Rot.from_matrix(Z(yaw)@X(-pitch)).as_rotvec()).as_matrix()
    i,j=ids.index('B_Neck'),ids.index('B_Head')
    m[i,:3,:3]=half@m[i,:3,:3]
    m[j,:3,:3]=half@half@m[j,:3,:3]
    m[j,:3,3]=joint(m,'Neck')+half@(joint(m,'Head')-joint(m,'Neck'))
    c=ids.index('B_Cheeks')
    m[c,:3,:3]=half@half@m[c,:3,:3]
    m[c,:3,3]=joint(m,'Head')+half@half@(joint(M,'Cheeks')-joint(M,'Head'))
    return m
def sep(a,t):
    d=t.near(a*.001)[0]
    idx=np.argmin(d)
    return 1000*d[idx]
def edges(mask):
    f=faces(mask)
    return np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
armEdges=edges((arm['L_']|arm['R_'])&distal)
bootEdges=edges(boot)
robe=np.flatnonzero(lab=='Robe')
outside=faces(np.isin(np.arange(len(v)),robe[:11*36]))
outside=outside[np.ptp((outside-robe.min())//36,axis=1)>0]
def crossing(w,tree,edges):
    a,b=w[edges].transpose(1,0,2)*.001
    ray=b-a
    d=tree.ray(a,unit(ray))[0]
    return np.count_nonzero(d<np.linalg.norm(ray,axis=1))
def pose_test(m,w):
    out={}
    for b in arm:
        phi=lambda v:np.degrees(np.arctan2(v[0],-v[1]))
        rot=lambda k:m[ids.index('B_'+b+k),:3,:3]
        pt=lambda k:joint(m,b+k)
        u=unit(pt('Foot')-pt('Thigh'))
        f=pt('Calf')-pt('Thigh')
        k=f-u*(u@f)
        if np.linalg.norm(k)<1:k=rot('Foot')@[0,-1,0]
        out[b+'knee']=(phi(k)-phi(rot('Foot')@[0,-1,0])+180)%360-180
        out[b+'wrist']=np.degrees(np.arcsin(np.clip(unit(pt('Hand')-pt('Forearm'))@rot('Hand')[:,1],-1,1)))
        out[b+'boot']=w[:len(v)][lab==b+'Boot',2].min()
    out['armEdgesInBody']=crossing(w,dist(w,lab=='Doublet'),armEdges)
    out['bootEdgesInRobe']=crossing(w,Tree(w*.001,outside),bootEdges)
    out['armEdgesInBelt']=crossing(w,dist(w,lab=='Belt'),armEdges)
    out['arms']=gap(w,dist(w,arm['L_']),arm['R_'])
    out['purse']=gap(w,dist(w,np.isin(lab,['Flap','Purse','Latch','Stud','Tab1','Tab-1'])),hands)
    out['dress']=gap(w,dist(w,arm['R_']|arm['L_']),lab=='Robe')
    out['floor']=w[:,2].min()
    out['height']=np.ptp(w[:,2])
    return out
def store(file,out):
    with open(A/file,'w') as stream:
        writer=csv.DictWriter(stream,fieldnames=out[0].keys(),delimiter='\t')
        writer.writeheader()
        for row in out:writer.writerow({k:f'{val:.3f}' if isinstance(val,(float,np.floating)) else val for k,val in row.items()})
def test():
    out=[];details=[];turns=[];worst=[]
    for role in roles:
        M=matrices(role)
        rows=[]
        for i,m in enumerate(M):
            w=scene(m)
            row=pose_test(m,w)
            rows.append(row)
            details.append(dict(role=role,frame=i,**row))
        vals={k:np.array([r[k] for r in rows]) for k in rows[0]}
        entry=dict(role=role,count=len(M),air=sum(np.minimum(vals['L_boot'],vals['R_boot'])>1))
        for k,r in vals.items():
            entry[k]=abs(r).max() if k.endswith(('knee','wrist')) or 'Edges' in k else r.min()
        for k in ('R_Hand','L_Hand','Club'):entry[k+'Step']=spins(M,k).max()
        out.append(entry)
        if role in ('Death','Dead'):continue
        for yaw,pitch in corners:
            results=[]
            for i,m in enumerate(M):
                t=look(m,yaw,pitch)
                w=scene(t)
                face=w[:len(v)][head&(v[:,2]>1492)]
                chest=w[:len(v)][np.isin(lab,['Collar','Binding'])]
                left=w[:len(v)][arm['L_']&fore];right=w[:len(v)][arm['R_']&fore]
                query=cKDTree(face)
                def closest(p):return query.query(p)[0].min()
                results.append(dict(role=role,yaw=yaw,pitch=pitch,frame=i,chin=closest(chest),
                    left=closest(left),right=closest(right),club=closest(w[len(v):])))
            turns.extend(results)
            idx=min(range(len(M)),key=lambda i:results[i]['chin'])
            t=look(M[idx],yaw,pitch)
            w=scene(t)
            at=joint(t,'Head')*.001+[0,0,.039]
            worst.append((f'{role} {idx}    {yaw:+}° {pitch:+}°',pic(draw(w,yaw-30,res=254,at=at,size=.47,ss=2))))
            print(role,yaw,pitch,*[f'{k} {min(r[k] for r in results):.2f}' for k in ['chin','left','right','club']])
    store('turns.tsv',turns)
    store('kinematics.tsv',out)
    store('joints.tsv',details)
    board('corners','Closest chin approach per living clip and corner    /    yaw then pitch',worst,4)
if __name__=='__main__':test()
