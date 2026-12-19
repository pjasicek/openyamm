from profile_fit import *
from studies import grip_checks
def heights(v=V):
    for labels in [('Skin','Arm','Neck'),('Cloak','Border','Binding')]:
        tri=v[T[np.isin(tags,labels)]]
        a,b=tri,np.roll(tri,1,1)
        tops=[]
        for x in range(65,171):
            m=(a[:,:,0]<x)!=(b[:,:,0]<x)
            p=a[m]+(b[m]-a[m])*((x-a[m][:,0])/(b[m][:,0]-a[m][:,0]))[:,None]
            tops.append(p[:,2].max())
        if labels[0]=='Skin':skin=np.array(tops)
        else:
            slope=np.diff(tops)
            corner=np.max(abs(np.diff(np.degrees(np.arctan(slope)))))
            assert slope.max()<0 and tops[0]-tops[-1]>=30 and max(tops-skin)<=30 and corner<20
            return [tops[0],tops[-1],max(tops-skin),corner]
def data():
    collar=[heights(V*[sign,1,1]) for sign in [1,-1]]
    back=[section(V,'Hair',z,0)[1] for z in range(1560,1319,-40)]
    assert max(abs(np.diff(back)))<=20 and max(abs(np.diff(back,2)))<=10
    print(collar,back)
    (out/'s2/shape.json').write_text(json.dumps(dict(collar=collar,hair=back),indent=2))
    for z in range(1424,1209,-4):
        gaps=[section(V,'Hair',z,x)[0]-section(V,['Cloak','Border','Binding'],z,x)[1] for x in [0,25,50,62,75]]
        if z%20==0 or not 0<gaps[0]<6:print(z,np.round(gaps,1))
    print('hand lengths',json.loads((work/'mesh.json').read_text())['lengths'])
    grip_checks()
    q=V[sections['cloak']]-V[sections['lining']]
    d=np.linalg.norm(q,axis=2)
    print('roll',d[:4].max(),'edge',d[0].min(),d[0].max(),d[:,0].min(),d[:,0].max())
    for name in ['hang','neck_0_-35','wide','overhead']:
        a=np.load(work/(name+'.npz'))
        t=a['contacts']
        if not len(t):continue
        for pair in set(map(tuple,tags[t])):
            m=(tags[t]==pair).all(1)
            pts=a['v'][T[t[m]]].mean((1,2))
            if name!='hang' and len(t)>30 and pair[0]!=pair[1]:continue
            print(name,*pair, len(pts),np.round(abs(pts[:,0]).min()),np.round(abs(pts[:,0]).max()), pts[:,1:].min(0).round(),pts[:,1:].max(0).round())
if __name__=='__main__':data()
