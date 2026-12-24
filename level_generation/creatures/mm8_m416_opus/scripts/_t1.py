import re
src=open(P_ if False else __file__.replace('_t1.py','low.py')).read().split("np.savez(P / 'work/_job.npz'")[0]
exec(src)
for n,R in zip(('eyeL','eyeR','mouth'),RG.sets):
    print(n,[r.shape for r in R][:1],len(R)); 
    for r in R: print((np.c_[640-r[:,0]/S_['k'],556-(r[:,2]-S_['z0'])/S_['k'],r[:,1]*1e3]).round(1)[[0,1,2,3,9,10,17,18,19,20,24,27,30,34,35] if len(r)>20 else slice(None)].tolist())
R=np.load(P/'work/_job.npz'); v=R['Head|rv'];f=R['Head|rf']
for l in border(f):
    if len(l)<40: p=v[l]; print(len(l),(np.c_[640-p[:,0]/S_['k'],556-(p[:,2]-S_['z0'])/S_['k'],p[:,1]*1e3]).round(0).tolist())
