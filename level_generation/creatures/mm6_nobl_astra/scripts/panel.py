"""Remove the static flaring bias after cloth clearance. Keep the wide lunge drape."""
from actions import *

def revise(name):
    a=dict(np.load(W/'before_3'/f'{name}.npz'))
    x,r=a['x'],a['r']
    knee=np.stack([x[:,ids[p+'Calf']] for p,_,_ in sides],1)
    lateral=np.max(abs(((knee-x[:,0,None])@r[:,0])[:,:,0]),axis=1)
    relax=1-ease((lateral-153)/89)
    if name=='Jog':
        lift=(trans(r[:,0])@r[:,ids['L Panel2']])[:,1,2]
        relax*=1-ease((lift-.72)/.14)
    for p,sign,_ in sides:
        for j,reduction in enumerate([6,34,68]):
            reduction=reduction if j else reduction*ease(1-(lateral-148)/35)
            k=ids[p+'Panel'+str(j)]
            x[:,k]-=r[:,k,:,0]*(sign*reduction*relax)[:,None]
            if j==2:
                lift=(trans(r[:,0])@r[:,k])[:,1,2]
                drop=14*ease(1-(lateral-148)/41)*ease(1-lift/.42)
                x[:,k]-=r[:,k,:,2]*drop[:,None]
    return a
if __name__=='__main__':
    for name in durations:np.savez(W/f'{name}.npz',**revise(name))
