from motion import *
import photos
from boards import caption
data=np.load(W/'motion.npz')
tri=np.vstack((T,F+len(V)))
labels=np.concatenate([tags,np.full(len(F),'Sword')])
groups=np.array([keys[i].replace('L ','').replace('R ','').split('_')[0] for i in idx[:,0]]+['Sword']*len(weapon['v']))
groups[np.unique(T[np.isin(tags,['Panel','Blue','Lining'])])]='Skirt'
def obj(role):
    return np.concatenate([np.load(W/f'{role}_{part}.npy') for part in ('skin','prop')],axis=1)
