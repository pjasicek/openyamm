from geo import *
g=np.load(P/'work/frozen/rig.npz'); PN=[str(x) for x in g['parts']]; pt=np.array(PN)[g['part']]; v=g['v']
for n in PN:
    k=pt==n
    if v[k][:,2].min()>1.7 or 'Eye' in n or n.startswith(('Head','Teeth','Hair')): print(n,k.sum(),v[k].min(0).round(3),v[k].max(0).round(3))
q=np.load(P/'work/frozen/geo_Head.npz'); print({k:q[k].shape for k in q.files})
z=np.load(P/'work/Head_mat.npz'); print({k:z[k].shape for k in z.files}, z['names'])
hf=g['f'][pt[g['f'][:,0]]=='Head']; print(len(hf))
