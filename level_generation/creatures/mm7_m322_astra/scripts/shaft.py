"""Fit only the reduced grasp to the corresponding existing staff. Work in Sword coordinates, mm."""
from grip import distance
from study import *
from scipy.spatial import cKDTree

def shape(m,i):
    p=m.json['meshes'][i]['primitives'][0]
    return m.accessor(p['attributes']['POSITION']),m.accessor(p['indices']).astype(int).reshape(-1,3)

def clearance(g,level,fit=False):
    staff=Glb(R/'assets_source/worlds/mm7/models/mm7_m322_staff.glb')
    v,t=shape(g,level)
    model=Model(g)
    joint=next(i for i,n in enumerate(g.json['nodes']) if n['name']=='Sword')
    M=model.world({})[joint]
    local=(v-M[:3,3])@M[:3,:3]*1000
    hand=(abs(local[:,1])<80)&(np.linalg.norm(local[:,[0,2]],axis=1)<85)
    ids=np.flatnonzero(hand[t].all(1))
    w,r=shape(staff,level)
    b=w[r]*1000.
    b=b[(b[:,:,1].min(1)<85)&(b[:,:,1].max(1)>-85)]
    def test(q):
        a=q[t[ids]]
        i,j=np.where(((a.max(1)[:,None]+4>=b.min(1))&(a.min(1)[:,None]-4<=b.max(1))).all(2))
        d=distance(a[i],b[j])
        return d.min(),t[ids[np.unique(i[d<.09])]]
    gap,hits=test(local)
    print('grasp',level,len(ids),'faces',len(hits),'contacting, minimum',gap)
    if not fit:return float(gap)
    # The coarsest shaft centre is ~6 mm further along local X. Move the
    # palm with it. Ease out to the unchanged wrist, then relieve short chords.
    centre=np.zeros_like(local)
    centre[:,0]=.17*local[:,1]
    centre[:,1]=local[:,1]
    direction=local-centre
    radius=np.linalg.norm(direction,axis=1)[:,None]
    direction/=np.maximum(radius,1.e-6)
    weight=np.clip((81-radius)/31,0,1)*np.clip((85-abs(local[:,1:2]))/24,0,1)
    delta=weight*np.array([0,0,.9,6.1])[level]*[1,0,0]
    for _ in range(60):
        gap,hits=test(local+delta)
        if not len(hits):break
        affected=np.unique(hits)
        d=cKDTree(local[affected]).query(local)[0]
        delta+=direction*weight*.25*np.exp(-(d[:,None]/14)**2)
    assert gap>.08,level
    after=local+delta
    def normal(points):
        a,b,c=points[t].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        return n/np.linalg.norm(n,axis=1,keepdims=True)
    turn=(normal(local)*normal(after)).sum(1).min()
    print('fit',level,'gap',gap,'max move',np.linalg.norm(delta,axis=1).max(),'cos',turn)
    assert turn>.65
    return delta@M[:3,:3].T*.001

if __name__=='__main__':
    source=P/'work/reduced.glb' if 'test' in sys.argv else P/'work/baked.glb'
    g=Glb(source)
    reference=Glb(P/'work/reduced.glb')
    for level in range(1,4):
        delta=clearance(reference,level,True)
        original=shape(reference,level)[0]
        for j in (level,level+4):
            p=g.json['meshes'][j]['primitives'][0]
            v=shape(g,j)[0]
            if j==level:
                d,ix=cKDTree(original).query(v)
                assert max(d)==0
                v+=delta[ix]
            else:
                v[:len(delta)]+=delta
            a=g.json['accessors'][p['attributes']['POSITION']]
            view=g.json['bufferViews'][a['bufferView']]
            offset=view.get('byteOffset',0)+a.get('byteOffset',0)
            assert 'byteStride' not in view and v.nbytes==view['byteLength']
            g.bin[offset:offset+v.nbytes]=v.astype('<f').tobytes()
            a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        assert clearance(g,level)>.07
    if 'test' not in sys.argv:g.write(P/'export/mm7_m322_astra.glb')
