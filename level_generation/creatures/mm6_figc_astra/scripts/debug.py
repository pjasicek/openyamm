from bind import *
def detail(q):
    pairs=hits(q)
    print(len(pairs),Counter(tuple(x) for x in labels[pairs]).most_common(20))
    for a,b in pairs[:5]:
        print(a,b,tris[[a,b]].tolist(),q[tris[[a,b]]].round(1).tolist())
if __name__=='__main__':
    detail(np.vstack([V,ref['Shield']+3000,ref['Axe']-3000]))
    for j in (0,1):
        b=sides[j]
        print('hand',handR[j]@(H[b+'Hand']-H[b+'Forearm']),np.linalg.det(handR[j]))
    print([(a,keys[idx[a,0]]) for a in range(3817,3859)])
