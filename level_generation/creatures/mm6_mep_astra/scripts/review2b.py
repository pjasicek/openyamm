"""Paired views. Freeze the original S2 poses so subsequent rig rebuilds preserve the comparison."""
from evidence import draw_head,readclip
from look import *

dest=out/'s2b'
dest.mkdir(exist_ok=True)
before=np.load(work/'s2b_before.npz')

def pair(role,i,yaw=0,pitch=0):
    name=f'{role}{i}'
    d=np.load(work/(role+'.npz'))
    x,q=d['x'][i],d['r'][i]
    if yaw or pitch:
        name+=f'_{yaw}_{pitch}'
        new=skin(*aim(x,q,role,i,yaw,pitch))
    else:
        new=readclip(role)[0][i]
    return (before[name],new),x,q

def bend(points):
    d=unit(np.diff(points,axis=0))
    return np.rad2deg(np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1)))

def portrait():
    stats={}
    rows=[]
    for role,y,p in [('Hit',-40,-16),('Walking',-40,-16),('Walking',40,16)]:
        poses,x,q=pair(role,12,y,p)
        cells=[]
        for a in [y*.55,y-90]:
            size=(326,354)
            cam=camera(*size,x[head]*.001,.538,a,6,2)
            cells.extend(draw_head(v,cam,size) for v in poses)
            if a==y*.55:
                front=cam[0]
        title=f'{role}   0.200 s    ·    yaw {y:+d}°   pitch {p:+d}°'
        rows.append((title+'                 front   /   S2   →   S2B                                      profile   /   S2   →   S2B',cells))
        if p<0:
            baseline=pair(role,12)[0]
            stats[role]=[]
            for v,base in zip(poses,baseline):
                # The visible centre ridge from the chin to the tip, in chest coordinates.
                ridge=(v[[295,845,860,875,890,905,935]]-x[spine])@q[spine]
                tipTravel=(v[935]-base[935])@q[spine]
                turn=bend(front(.001*v[[295,860,935]])[:,:2])[0]
                stats[role].append(dict(front_turn_deg=turn,chin_x_mm=ridge[0,0],tip_x_mm=ridge[-1,0],
                                        lateral_travel_mm=tipTravel[0],ridge_turns_deg=bend(ridge)))
            assert abs(stats[role][1]['lateral_travel_mm'])>2*abs(stats[role][0]['lateral_travel_mm'])
    plate(rows,dest/'beard.png')
    rows=[]
    for role,i,y,p in [('Standing',0,0,0),('Fidget',160,0,0),('Hit',12,-40,16)]:
        poses,x,q=pair(role,i,y,p)
        cells=[]
        S=q[spine]
        at=(x[spine]+S@[0,78,392])*.001
        for direction in ([-1,0,0],[0,1,0]):
            size=(322,304)
            cam=camera(*size,at,.312,up=S[:,2],direction=S@direction)
            cells.extend(draw_head(v,cam,size) for v in poses)
        title=f'{role}   {i/60:.3f} s    ·    yaw {y:+d}°   pitch {p:+d}°'
        rows.append((title+'                 profile   /   S2   →   S2B                                  nape   /   S2   →   S2B',cells))
        stats[role+'_tail_deg']=[bend(v[2526:2626].reshape(5,20,3).mean(1)) for v in poses]
    assert max(stats['Standing_tail_deg'][1])<40
    plate(rows,dest/'tail.png')
    return stats

def landing():
    rows=[];stats={}
    for role,i in [('Death',66),('Death',78),('Dead',0)]:
        poses,x,q=pair(role,i)
        cells=[]
        for yaw,pitch in [(-90,0),(0,82)]:
            size=(350,298)
            cam=camera(*size,(0,.408,.312),.503,yaw,pitch)
            cells.extend(bg(picture(size,cam,v*.001)) for v in poses)
        title=f'{role}   {i/60:.3f} s'
        rows.append((title+'                        profile   /   S2   →   S2B                                                       front from above   /   S2   →   S2B',cells))
        stats[role+str(i)]=[v[3646:3666,2].mean()-v[3466:3486,2].mean() for v in poses]
    assert stats['Dead0'][1]<0<stats['Dead0'][0]
    plate(rows,dest/'landing.png')
    return stats

def compare():
    # Allow only the refit to the floor on the falling body and the three adjustments.
    diffs={};floor={}
    for r in roles:
        d=np.load(work/(r+'.npz'))
        delta=d['x']-before[r+'_x']
        dr=d['r']-before[r+'_q']
        skip=[beard,tip,wrap,trail]
        if r in ('Death','Dead'):
            dz=delta[:,hips,2].copy()
            floor[r]=[dz.min(),dz.max()]
            delta[:,1:pole,2]-=dz[:,None]
            skip.extend([sash,tie,end])
        mask=~np.isin(np.arange(len(keys)),skip)
        assert np.max(abs(dr[:,mask]))<1e-8
        diffs[r]=np.max(abs(delta[:,mask]))
        assert diffs[r]<.001
    return dict(other_joint_error_mm=diffs,body_floor_shift_mm=floor)

if __name__=='__main__':
    data=dict(head=portrait(),fringe_above_band_mm=landing(),**compare())
    (dest/'comparison.json').write_text(json.dumps(data,indent=2,default=lambda v:v.tolist()))
    print(data)
