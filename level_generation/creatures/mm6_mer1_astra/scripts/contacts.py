"""Second review. Contacts and action timings on the exported mesh, in mm."""
from measures import *
main=np.array(names)[J[np.arange(len(v)),W.argmax(1)]]
def height(w,labels):return w[:len(v)][np.isin(lab,labels),2].min()
def flex(m,b):
    u=unit(joint(m,b+'Forearm')-joint(m,b+'UpperArm'))
    d=unit(joint(m,b+'Hand')-joint(m,b+'Forearm'))
    return np.degrees(np.arccos(np.clip(u@d,-1,1)))
grip=[]
for i,m in enumerate(matrices('Attack')[5:56],5):
    w=scene(m)
    thumb=w[:len(v)][main=='R_Thumb2']
    r=dict(frame=i)
    for k,label in enumerate(['index','middle']):
        t=dist(w,np.char.startswith(main,'R_Finger'+str(k)))
        r[label]=min(t.signed(thumb*.001))*1000
    grip.append(r)
assert len(grip)==51 and all(abs(r[k])<1 for r in grip for k in ('index','middle'))
store('opposition.tsv',grip)
profiles=[]
for role in ('Attack','Hit','Death','Fidget','Jog'):
    for i,m in enumerate(matrices(role)):
        w=scene(m)
        face=w[:len(v)][lab=='Face']
        row=dict(role=role,key=i)
        for side in ['R_','L_']:
            row[side+'flex']=flex(m,side)
            row[side+'footForward']=-joint(m,side+'Foot')[1]
            row[side+'kneeZ']=joint(m,side+'Calf')[2]
            row[side+'palmZ']=height(w,side+'Palm')
            row[side+'shoulderZ']=height(w,side+'Sleeve')
        row['headZ']=face[:,2].min()
        row['headRestX']=v[lab=='Face'][face[:,2].argmin(),0]
        row['hemZ']=height(w,'Robe')
        row['doubletZ']=height(w,'Doublet')
        row['purseZ']=height(w,'Purse')
        row['purseForward']=-w[:len(v)][lab=='Purse',1].mean()
        row['purseHand']=gap(w,dist(w,np.isin(lab,['Purse','Latch','Flap','Stud'])),lab=='R_Palm')
        profiles.append(row)
store('contact.tsv',profiles)
