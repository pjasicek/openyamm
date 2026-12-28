from play import *
def widths(x):
    return np.linalg.svd(x-x.mean(-2,keepdims=True),compute_uv=False)[...,:2]
r=np.stack([np.flatnonzero(lab==b+'_Sleeve').reshape(-1,14)[7:] for b in 'RL'])
for role in roles:
    M=matrices(role)
    x=np.array([scene(m)[r] for m in M])
    size=widths(x)/widths(v[r])
    print(role,'elbow',size[:,:,:6].min().round(3),'fore',size[:,:,6:].min().round(3),'min at',*(int(i) for i in np.unravel_index(size.argmin(),size.shape)))
