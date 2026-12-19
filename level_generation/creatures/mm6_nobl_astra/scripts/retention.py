from actions import *
cases=dict(Standing=('nobleman','Standing'),Walking=('nobleman','Walking'),Walk2=('nobleman','Walking'),
           Jog=('nobleman','Running'),Running=('clansoldier','Running'),Sprint=('clansoldier','Running'),
           Hit=('nobleman','Hit'),Death=('lichking','Death2'),Attack=('nobleman','AttackMelee'),Fidget=('highwayman','Fidget2'))
def leglen(d):return sum(length(d[p]-d[q]) for p,q in [('L Thigh','L Calf'),('L Calf','L Foot')])
def measure(d):
    shoulder=d['L UpperArm']-d['R UpperArm']
    return np.array([length(np.ptp(d['Spine2'],0)),np.ptp(np.rad2deg(np.unwrap(np.arctan2(shoulder[:,1],shoulder[:,0]))))])
def check_gait(name,a):
    before=np.load(W/'before_2b'/f'{name}.npz')
    legs=[ids[p+k] for p,_,_ in sides for k in ('Thigh','Calf','Foot','Toe0','Knee','Greave')]
    assert np.array_equal(a['t'],before['t'])
    assert length(a['x'][:,legs]-before['x'][:,legs]).max()<.001,name
    assert abs(a['r'][:,legs]-before['r'][:,legs]).max()<1e-5,name
    x=a['x']
    hem=ids['Cape_3_3']
    def angle(v):
        return np.rad2deg(np.arctan2(-v[:,1],v[:,2])).mean()
    if name=='Standing':
        assert 4<=length(np.ptp(x[:,ids['Spine2']],axis=0))<=6
        assert 4.5<=np.ptp(x[:,hem,2])<=5.5
    elif name=='Walk2':
        assert 12<=angle(x[:,ids['Cape_3_0']]-x[:,hem])<=15
    elif name=='Jog':
        assert .45<=np.ptp(x[:,hem,0])/np.ptp(before['x'][:,hem,0])<=.55
    elif name in ('Running','Sprint'):
        old=before['x']
        chest=ids['Spine2']
        assert 6<=angle(x[:,chest]-x[:,0])-angle(old[:,chest]-old[:,0])<=8
import csv
with (R/'transfers.csv').open('w') as f:
    writer=csv.writer(f)
    writer.writerow('clip donor action leg_scale source_chest_mm fitted_chest_mm chest_percent source_yaw_deg fitted_yaw_deg yaw_percent'.split())
    for name,(who,role) in cases.items():
        a=np.load(W/f'{name}.npz')
        if name in gaits or name=='Standing':check_gait(name,a)
        d=donor(who,role,np.linspace(0,1,121))[0]
        rest=dict(zip(data(who)[1],poses(who,None,0)[0]))
        factor=leglen(where)/leglen(rest)
        src=measure(d)
        fitted=measure({k:a['x'][:,i] for k,i in ids.items()})
        ratio=fitted/np.maximum(src*[factor,1],.0001)
        row=[name,who,role,*np.round([factor,src[0],fitted[0],100*ratio[0],src[1],fitted[1],100*ratio[1]],3)]
        if src[0]<.001:row[6]='static'
        assert ratio[1]>=.85 and (src[0]<.001 or ratio[0]>=.85),row
        writer.writerow(row)
        print(*row)
