"""Short review strips with the free hand seen from both sides."""
from film import *

def right(c,keys):
    _,W=g.world(c)
    rows=[[],[]]
    sel=np.r_[np.isin(tagsV,['PalmR','CuffR','StudR']),np.ones(len(pv),bool)][faces].all(1)
    for i in keys:
        v,f,col=scene(W,i)
        M=W['B_R_Hand'][i]
        x=(v-C@M[:3,3])@C@M[:3,:3]
        for j,(a,b) in enumerate([(133,-33),(-25,53)]):
            im=fast.draw(x,f[sel],col[sel],a,b,[.005,.074,.032],.292,320,2)
            rows[j].append(tag(im[:,30:290],i))
    return rows

def profile():
    _,W=g.world('Standing')
    x=vertices(W,0)[:,2].max()
    src=Image.open(P/'review/lead_native/stand.png').convert('RGB')
    row=[np.array(src.crop((868,0,1184,788)))/255]
    for a in [-90,90]:
        row.append(drawing(W,0,a,0,[0,-.144,x/2],x*788/772,788)[:,194:594])
    # Show the entire garment profile without the guard in front of it.
    sel=np.isin(tags,['Doublet','Binding','Belt','Buckle','Panels','Hem'])
    row.append(fast.draw(body.V@C.T,F[sel],body.C[sel],-90,0,[0,-.01,1.085],.664,788)[:,118:670])
    fast.save([row],O/'profile.png')

def checks():
    with (O/'checks/outline.txt').open('w') as out:
        _,w=g.world('Standing')
        v=vertices(w,0)
        sel=ids('B_Head')&(tagsV=='Skin')
        # Use the connected vault to exclude both ears from the width.
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        i,j=fast.edges(F[tags=='Skin']).T
        a=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(v),len(v)))
        _,part=connected_components(a,directed=False)
        sel&=part==part[np.argmax(v[:,2]*sel)]
        temple=np.ptp(v[sel&(v[:,2]>1.57),0])
        chin=np.ptp(v[sel&(v[:,1]<-.132)&(v[:,2]<1.454),0])
        assert .4<chin/temple<.6
        print('temples excluding ears above 1570, chin below 1454, tail and tie widths mm',
              np.round(1000*np.array([temple,chin,np.ptp(v[tagsV=='Lock',0]),np.ptp(v[tagsV=='Tie',0])]),2),file=out)
        print('crown-chin mm',round(1000*(v[sel,2].max()-v[sel&(v[:,1]<-.116),2].min()),2),file=out)
        for c,keys in [('Walking',[0,9]),('Jog',[5,15,17])]:
            t,w=g.world(c)
            tip,index=ids('B_R_Finger03'),ids('B_R_Finger1')
            distal,first=F[tip[F].all(1)],F[index[F].all(1)]
            gap=[]
            for i in range(len(t)):
                x=vertices(w,i)
                gap.append(1000*min(abs(fast.nearest(x[tip],x,first,.1)[0]).min(),
                                    abs(fast.nearest(x[index],x,distal,.1)[0]).min()))
            print(c,'distal thumb to index mm',min(gap),max(gap),file=out)
            assert max(gap)<3
            for i in keys:
                a=(vertices(w,i)-center(w,i,'B_Pelvis'))@C@w['B_Pelvis'][i,:3,:3]
                h=a[tagsV=='Hem'][:54].reshape(9,6,3).mean(1)[:,2]*1000
                print(c,i,'front border centres mm',h.round(1),'range',round(np.ptp(h),2),file=out)
                assert np.ptp(h)<65
        t,w=g.world('Fidget')
        q=w['Sword'][34:81,:3,0]@C.T
        tilt=np.degrees(np.arctan2(-q[:,1],q[:,2]))
        print('profile shaft forward degrees 34-80',tilt.min(),tilt.max(),file=out)
        d=np.linalg.norm(w['B_R_Hand'][:,:3,3]-w['B_R_Forearm'][:,:3,3],axis=1)
        print('Fidget forearm length R mm',d.min()*1000,d.max()*1000,file=out)
        assert np.ptp(d)<.001 and max(tilt)<12

if __name__=='__main__':
    checks()
    profile()
    for c in ('Fidget','Walking','Jog'):strip(c,bodyOnly=True)
    fast.save(right('Walking',[0,4,8,12,16,20,25,30])+
              right('Hit',[1,2,3,4,12,20,21,22])+
              right('Fidget',[3,5,7,10,15,20,25,55])+
              right('Fidget',[91,93,95,98,101,103,105,107]),O/'right.png')
