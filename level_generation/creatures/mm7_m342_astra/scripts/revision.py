"""Stage 1b measurements from the final Blender triangles in millimetres."""
from measure import *
import fairing
sections=json.loads((work/'sections.json').read_text())
paths=json.loads((work/'rings.json').read_text())

def level(names,z):
    t=v[tri[np.isin(tags,names)]].reshape(-1,3,3)
    a,b=t,np.roll(t,1,1)
    m=(a[:,:,2]<=z)!=(b[:,:,2]<=z)
    a,b=a[m],b[m]
    return a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]

def bends(direction):
    u=unit(direction)
    return np.degrees(np.arccos(np.clip((u[:-1]*u[1:]).sum(1),-1,1)))

def checks():
    z=land['cheek'][2]
    face=np.ptp(level(['Face'],z)[:,0])
    neck=np.ptp(level(['Neck'],1428)[:,0])
    widths={k:float(np.ptp(level(['Hair'],land[k][2])[:,0])) for k in ('seam','chin')}
    info=dict(face_mm=float(face),neck_mm=float(neck),neck_ratio=float(neck/face),reference_neck_ratio=(774-497)/(810-491),
              hair_width_mm=widths,hair_ratio={k:x/float(face) for k,x in widths.items()})
    hair=v[np.unique(tri[tags=='Hair'])]
    info['hair_min_y_mm_below_shoulders']=float(hair[hair[:,2]<1385,1].min())
    # End widths along the rolled edge, from groove to groove. Three spans per wave.
    edge=v[sections['waves_R'][-1][11:0:-1]+sections['waves'][-1][:12]]
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(edge,axis=0),axis=1))]
    info['lock_end_mm']=np.diff(np.interp(np.arange(.5,22,3),range(len(arc)),arc)).round(2).tolist()
    info['lips_mm']=dict(upper=land['lip_top'][2]-land['seam'][2],lower=land['seam'][2]-land['lip_bottom'][2],
                         corners=[land['corner'+s][2]-land['seam'][2] for s in ('','_R')])
    info['eyes_mm']=[]
    for s,sign in [('',1),('_R',-1)]:
        iris=v[np.unique(tri[tags=='Iris'])]
        info['eyes_mm'].append([land['lid_top'+s][2]-land['lid_low'+s][2],
                               (land['outer'+s][0]-land['inner'+s][0])*sign,
                               float(np.ptp(iris[iris[:,0]*sign>0,0]))])
    i,j=np.array(fairing.pairs(v,tri,tags,set())['Hair']).T
    x,y,z=v[tri].mean(1).T
    above=(abs(x)>60)&(y<55)&(z>1535)&(z<1610)
    near=above[i]|above[j]
    n=fairing.normals(v,tri)
    angles=np.degrees(np.arccos(np.clip((n[i]*n[j]).sum(1),-1,1)))
    info['temple_deg']=float(angles[near].max())
    hem=np.diff(v[sections['folds'][-1]],axis=0)
    info['hem']=[len(hem),float(np.linalg.norm(hem,axis=1).max()),float(bends(hem).max())]
    info['sleeve_sides']=list(map(len,sections['sleeve'][:17]))
    sleeve=sections['sleeve']
    info['shoulder_drop_mm']=float(max(v[sleeve[0],2])-max(v[sleeve[2],2]))
    info['sole_thickness_mm']=np.round(v[sections['shoe9'],2]-v[sections['shoe0'],2],3).tolist()
    info['heel_mm']=float(max(v[sections['shoe9'],2])-min(v[sections['heel'],2]))
    holes=np.unique(tri[tags=='Bore'])
    info['eyelets']=sum((tri[tags=='Bore']==k).sum()>=6 for k in holes).item()
    info['finger_bends_deg']=[]
    for j,path in enumerate(paths):
        center=np.array([v[path[i]].mean(0) for i in [0,2,3,5]])
        axis=np.array([.425 if j<5 else -.425,-.15,-.893])
        info['finger_bends_deg'].append(bends(np.vstack([axis,np.diff(center,axis=0)])).round(2).tolist())
    info['ratios']=(np.array(stats['digit_lengths_mm']).reshape(2,5)/np.array(stats['digit_lengths_mm']).reshape(2,5)[:,2:3]).round(4).tolist()
    return info
def validate(info):
    assert max(info['hair_ratio'].values())<=1.6 and info['hair_min_y_mm_below_shoulders']>0
    assert len(info['lock_end_mm'])==7 and min(info['lock_end_mm'])>=25 and info['temple_deg']<=25
    lips=info['lips_mm']
    assert max(lips['corners'])<=0 and np.ptp(lips['corners'])<=.7
    assert 7<=lips['upper']<=8 and 9<=lips['lower']<=11
    for height,width,iris in info['eyes_mm']:
        assert 10<=height<=11 and 28<=width<=31 and 11<=iris<=12
    assert abs(info['neck_ratio']/info['reference_neck_ratio']-1)<=.05
    assert 40<=info['shoulder_drop_mm']<=60 and min(info['sleeve_sides'])>=16
    assert info['hem'][1]<=25 and info['hem'][2]<=20
    # The opposed thumb has a different joint layout.
    for hand in np.array(info['finger_bends_deg']).reshape(2,5,3):
        assert np.all(hand[1:]>=[15,20,10]) and np.all(hand[1:]<=[25,35,20])
        assert np.all(np.diff(hand[1:],axis=0)>0)
    assert min(info['sole_thickness_mm'])>=8 and max(info['sole_thickness_mm'])<=10
    assert 25<=info['heel_mm']<=30 and info['eyelets']==32

if __name__=='__main__':
    data=checks()
    print(data)
    validate(data)
