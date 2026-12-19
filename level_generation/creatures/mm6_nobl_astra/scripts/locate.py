from motion import *
a=np.load(W/f'{sys.argv[1]}.npz')
if 'half' in sys.argv:
    from between import half
    _,h,g=half(a['t'],a['x'],a['r'])
    a=dict(x=h,r=g)
for f in (int(z) for z in sys.argv[2:] if z.isdigit()):
    x,r=a['x'][f],a['r'][f]
    v=skin(x,r)
    hits=pairs(v)
    print(f)
    for k in sorted(set(map(tuple,labels[hits]))):
        sub=hits[(labels[hits]==k).all(1)]
        nodes=[' '.join(sorted(set(np.array(keys)[weights[faces[ids[ids<len(T)]]].argmax(2)].ravel()))).replace('Bip01 ','') for ids in sub.T]
        p=faces[sub].ravel()
        p=p[p<len(V)]
        print('/'.join(k),*nodes,V[p].mean(0).round().astype(int),p.min(),p.max())
    for part,_,_ in sides:
        print(part,'elbow',round(angle(*np.diff(x[[ids[part+n] for n in ('UpperArm','Forearm','Hand')]],axis=0))), 'ankle',log(r[ids[part+'Calf']]).round(2))
