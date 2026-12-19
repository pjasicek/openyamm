"""Motion gates against half-frame displacement in world coordinates."""
from audit import *
import csv
plate=P/'review/s3'
old=work/'pre3'
def rate(role,end):
    g=load_clip(role)
    def loc(n):return (g[:,index[n]]@bind[index[n]])[:,:3,3]
    x=np.stack([loc(n) for n in ('Spine3','L Hand','R Hand')],1)
    v=np.linalg.norm(np.diff(x,axis=0),axis=-1)*.06
    def longest(row):
        return max(np.diff(np.r_[-1,np.flatnonzero(row>=.15),len(row)])-1)
    gap=list(map(longest,v[:end].T))
    print(role,'slow frames',gap,'min',v[:end].min(0))
    with (plate/(role+'_speed.csv')).open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['start_s','chest_m_s','left_m_s','right_m_s'])
        writer.writerows(np.c_[np.arange(len(v))/60,v].round(5))
    pole=g[:,index['B_Staff']]@bind[index['B_Staff']]
    axis=pole[:,:3,2]
    gem=loc('Socket_Staff_Head')
    face=loc('Head')
    palms=np.stack([loc('Socket_Palm_'+side) for side in ['Left','Right']],axis=1)
    tilt=np.degrees(np.arctan2(axis[:,0],axis[:,1]))
    for k in (range(10,37,2) if role=='Strike' else [30,35,36,39,42,45,48,50,51,55,72,74,75,76,77,78,96]):
        print(k,'%.2f %.2f %.2f'%tuple(v[min(k,len(v)-1)]),'axis',round(tilt[k]),'head',round(face[k,2]),'hands',palms[k,:,2].round().astype(int),'gem',gem[k].round().astype(int))
    if role=='Death':
        print('match',np.array_equal(g[-1],load_clip('Dead')[0]))
        for k in [35,36,49,50,51]:
            hand=apply(g[k,index['R Hand']],signs[1]*(B+basis@grip))
            print(k,'slide',(hand-pole[k,:3,3])@axis[k],'sway',safe_angle(g[35,index['Spine3'],:3,2],g[k,index['Spine3'],:3,2]))
    else:
        for i in [20,31]:
            print('occlusion',i,visibility(g[i],skinning(g[i]),apply(pole[i],wood)))
    return v,gap
if __name__=='__main__':
    a,x=rate('Strike',36)
    b,y=rate('Death',76)
    other=[j for j,n in enumerate(names) if not n.endswith(' Wing')]
    for role in clips:
        assert np.array_equal(np.load(work/'pre4/work/s2'/(role+'_bake.npy'))[:,other],load_clip(role)[:,other])
    assert max(x+y)<=4
    assert np.array_equal(load_clip('Death')[-1],load_clip('Dead')[0])
