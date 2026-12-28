"""Verify the cut, the backing, and the accepted trajectories in the exported GLBs."""
import csv
from scipy.spatial import cKDTree
from view import Model, new, P, OUT, np
m=Model(new)
before=Model(P/'work/a3')
panels=np.load(P/'work/panels.npz')
order=np.load(P/'work/M440_order.npy')
inverse=np.full(order.max()+1,-1)
inverse[order]=np.arange(len(order))
skin,lining,top=inverse[panels['ids']].T
assert min(skin.min(),lining.min(),top.min())>=0
assert np.array_equal(m.j[skin],m.j[lining]) and np.allclose(m.w[skin],m.w[lining])
assert np.array_equal(m.j[skin],m.j[top]) and np.allclose(m.w[skin],m.w[top])
assert np.all(m.parts[lining]=='Harness')
# Check the actual face correspondence, including orientation.
def connectivity(ids):
    local=np.full(len(m.v),-1)
    local[ids]=np.arange(len(ids))
    remap=inverse[order]
    assert np.array_equal(m.v[:m.count],m.v[remap])
    assert np.array_equal(m.j[:m.count],m.j[remap]) and np.array_equal(m.w[:m.count],m.w[remap])
    f=local[remap[m.f[m.f.max(1)<m.count]]]
    f=f[f.min(1)>=0]
    return set(map(tuple,np.take_along_axis(f,(f.argmin(1)[:,None]+np.arange(3))%3,axis=1)))
base=connectivity(skin)
inner={(x,z,y) for x,y,z in connectivity(lining)}
assert inner and inner.issubset(base)
assert inner==connectivity(top)
club_order=np.load(P/'work/Club_order.npy')
source=np.load(P/'work/Club.npz')
assert np.array_equal(m.v[m.count:],source['v'][club_order].astype('f'))
assert np.array_equal(np.unique(m.v[m.count:],axis=0),np.unique(before.v[before.count:],axis=0))
length=lambda v:1000*np.linalg.norm(v,axis=-1)
print(len(skin),'backing vertices,',len(inner),'matching triangles,',len(panels['rim']),'rim edges')
rest=length(m.v[top]-m.v[lining])
print('Rest thickness mm',rest.min(),rest.max())
assert rest.min()>=8 and rest.max()<=12
def head_gear(model):
    v=model.v[model.owner=='B_Head']
    centre=np.linalg.inv(model.ib[list(model.names).index('B_Head')])[:3,3]
    return v-centre
idx=np.isin(m.parts,['Helmet','Horn'])
oldhat=cKDTree(head_gear(before))
centre=np.linalg.inv(m.ib[list(m.names).index('B_Head')])[:3,3]
offset=1000*oldhat.query(m.v[:m.count][idx]-centre)[0]
assert offset.max()<.001
print('A3 helmet position residual relative to head, mm',offset.max(),len(offset),'vertices')
sample=m.pose('Standing',0)[0][:m.count]*1000
face=sample[m.parts=='Face']
hat=m.v[:m.count][m.parts=='Crest']-centre
band=sample[m.parts=='Crest'][(hat[:,1]>.040)&(hat[:,1]<.070)&(abs(hat[:,0])<.153)]
low=face[face[:,1]<face[:,1].min()+94]
print('Standing jaw width mm',np.ptp(low[:,0]),'band',np.ptp(band[:,0]))
assert np.ptp(low[:,0])<=np.ptp(band[:,0])
with (OUT/'harness.csv').open('w') as stream:
    writer=csv.writer(stream)
    writer.writerow(['clip','keys','max_separation_bound_mm','worst_second','min_thickness_mm','max_thickness_mm',
                     'A3_club_world_delta_mm','A3_rotation_max_delta_except_cloth_and_carry'])
    for a in m.g.j['animations']:
        c=a['name']
        t,W,M=m.world(c)
        ta,old,_=before.world(c)
        assert np.array_equal(t,ta)
        diff=max(abs(W[k][:,:3,:3]-old[k][:,:3,:3]).max() for k in before.names
                 if k not in ('Front','SkirtR','SkirtL','Club','B_R_ForearmTwist','B_R_Forearm','B_R_Hand')
                 and not k.startswith('B_R_Finger'))
        assert diff<1e-5
        club=length(W['Club'][:,:3,3]-old['Club'][:,:3,3]).max()
        bounds=[]
        for i in range(len(t)):
            v=m.pose(c,i)[0]
            thick=length(v[top]-v[lining])
            bounds.append([length(v[skin]-v[lining]).max(),thick.min(),thick.max()])
        sep,lo,hi=np.array(bounds).T
        assert sep.max()<5 and lo.min()>=8 and hi.max()<=12
        live=(t>.146)&(t<t[-1]-.146)
        if c not in ('Standing','Dead'):
            assert np.allclose(W['Club'][live,:3,:3],old['Club'][live,:3,:3],atol=1e-5)
        writer.writerow([c,len(t),round(sep.max(),6),round(t[sep.argmax()],5),
                         round(lo.min(),3),round(hi.max(),3),round(club,5),diff])
        print(c,len(t),sep.max(),lo.min(),hi.max(),club,diff)
