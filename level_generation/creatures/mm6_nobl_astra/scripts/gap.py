from actions import *
from scipy.spatial import cKDTree
legTri=T[np.isin(surface['tags'],['Trousers','Steel','Gold','Boot','Return'])&(V[T[:,0],2]<865)&(T[:,0]<s["panels"][0])]
def gap(v):
    start=s['panels'][0]
    row=v[start+55:start+110].reshape(5,11,3)[2:]
    a,b,c=v[legTri].transpose(1,0,2)
    tri=np.vstack([a+(b-a)*i/6+(c-a)*j/6 for i in range(7) for j in range(7-i)])
    d=cKDTree(tri).query(row)[0]
    return d.min(1)
if __name__=='__main__':
    for name in sys.argv[1:] or durations:
        a=np.load(W/f'{name}.npz')
        from between import half
        t,x,r=half(a['t'],a['x'],a['r'])
        gaps=np.array([gap(skin(h,m)) for h,m in zip(x,r)])
        for j in np.nonzero(gaps.max(1)>47)[0]:
            print(j,gaps[max(j-1,0):j+2].round().astype(int).ravel(),np.round([(x[j,ids[p+'Calf']]-x[j,0])@r[j,0] for p,_,_ in sides]).astype(int).ravel())
        print(name,gaps.min(0).round(),gaps.max(0).round(),gaps.argmax(0),gaps.max(1).round().astype(int)[::4])
