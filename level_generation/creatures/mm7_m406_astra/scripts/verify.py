"""Half-frame checks against the armature as evaluated in the saved Blender source."""
from study import *
from reels import actual
def plates():
    for j,l in enumerate(sides):
        g=s['legs'][j]
        for lo,hi,bone in [(578,660,'Thigh'),(677,719,'Calf_h'),(733,944,'Calf')]:
            yield l+bone,sum((r for i,r in g.items() if lo<=int(i)<=hi),[])
        yield l+'Foot',s['feet'][j]
        yield l+'Forearm',sum(s['arms'][j][11:],[])
        yield l+'Hand',s['hands'][j]
    yield 'Head',np.unique(T[np.isin(tags,['Face','Beard','Eye','Band','Crest','Dome'])])
def measure(role):
    v=actual(role)
    x=data[role+'X']*1000
    q=data[role+'R']
    angular=q[1:]@trans(q[:-1])
    maxstep=float(np.degrees(np.arccos(np.clip((np.trace(angular,axis1=-2,axis2=-1)-1)/2,-1,1))).max())
    assert maxstep<60,(role,maxstep)
    row={'max_joint_step_deg':round(maxstep,3)}
    plate={}
    for k,j in plates():
        i=index[k]
        goal=(V[j]-heads[i])@trans(q[:,i])+x[:,i,None]
        d=norm(v[:,j]-goal)
        assert d.max()<1,(role,k,d.max())
        plate[k]=round(float(d.max()),5)
    row['plate_to_bone_max_mm']=plate
    # Compare the plate rims with their rigid rest offset from the same joint at the same time.
    row['rim_error_mm']=max(plate.values())
    row['floor_mm']=v[:,:,2].min(1)[[np.argmin(v[:,:,2].min(1)),np.argmax(v[:,:,2].min(1))]].tolist()
    assert np.abs(row['floor_mm']).max()<20
    sq=x[:,-1]
    sword=q[:,-1]@axes[-1]
    h=index['R Hand']
    inv=trans(q[:,h]@axes[h])
    assert abs(inv@sword-socket[:3,:3]).max()<1e-5
    row['socket_error_mm']=float(abs(mv(inv,sq-x[:,h])-socket[:3,3]).max())
    assert row['socket_error_mm']<.001,row['socket_error_mm']
    for j,l in enumerate(sides):
        d=norm(np.array([gap(z,j) for z in v]))
        for side,values in zip(('front','back'),d.T):
            assert values.max()<=50,(role,l,side,values.max())
            row[l+side+'_lining_to_thigh_mm']=[round(float(values.max()),2),int(values.argmax())]
    ia,ib=index['L UpperArm'],index['R UpperArm']
    axis=x[:,ia]-x[:,ib]
    angle=np.unwrap(np.arctan2(axis[:,1],axis[:,0]))
    row['twist_deg']=float(np.degrees(np.ptp(angle)))
    chest=x[:,index['Spine2']]
    dist=norm(np.ptp(chest,axis=0))
    row['chest_range_mm']=np.ptp(chest,axis=0).round(2).tolist()
    if role!='Dead':
        pts=fromfile(role)[0]
        donor=norm(np.ptp(pts['Spine2'],axis=0))
        row['trunk_pct']=round(float(100*dist/(donor*.935)),2)
    if role=='Attack':
        tip=v[:,len(V)+np.argmax(weapon['v'][:,1])]
        vel=np.gradient(tip,axis=0)*.06
        d=mv(trans(sword),vel)
        slap=np.degrees(np.arctan2(abs(d[:,2]),d[:,0]))
        row.update(drop=float(x[0,0,2]-x[:,0,2].min()),tip_speed=float(norm(np.diff(tip,axis=0)).max()*.06),
                   hand_speed=float(norm(np.diff(x[:,h],axis=0)).max()*.06),max_edge_error=float(max(slap[33:49])),
                   impact_xyz_mm=tip[45].round(1).tolist())
        assert row['drop']>60 and row['max_edge_error']<15 and row['twist_deg']>60
        assert row['tip_speed']>25 and row['hand_speed']>12 and np.ptp(chest[:,1])>400
        with (out/'edge.csv').open('w') as f:
            print('seconds,speed_m_s,edge_m_s,flat_m_s,angle_degrees,tip_height_mm',file=f)
            for i in range(len(tip)):
                print(','.join(f'{a:.4f}' for a in [i/60,norm(vel[i]),d[i,0],d[i,2],slap[i],tip[i,2]]),file=f)
    if role=='Standing':
        for name,ids in [('dome',np.unique(T[tags=='Dome'])),('spike',np.unique(T[tags=='Crest']))]:
            row[name+'_mm']=float(v[0,ids,2].max())
    if role in stride or role=='Standing':assert abs(v[-1]-v[0]).max()<.01
    if role in ['Attack','Fidget','Hit','Death']:
        stand=actual('Standing')[0]
        assert abs(v[0]-stand).max()<.01
        if role!='Death':assert abs(v[-1]-stand).max()<.01
    if role=='Dead':assert abs(v-actual('Death')[-1]).max()<.01
    print(role,row['rim_error_mm'],max(v[0] for k,v in row.items() if 'lining' in k),row.get('trunk_pct'),flush=True)
    return row
if __name__=='__main__':
    report={k:measure(k) for k in roles}
    (out/'measurements.json').write_text(json.dumps(report,indent=2))
    assert not any(json.loads((out/'contacts.json').read_text()).values())
