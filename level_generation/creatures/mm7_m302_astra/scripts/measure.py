from draw import *
import csv
v,n,M=frame('Standing',0)
height=v[:,1].max()
print('Standing height',height)
def cloud(s):return v[np.isin(parts,s.split())]
# Use crown to jaw under the moustache, deltoid span at 72%, buckle and knee pivots from soles.
print('head',100*(1-cloud('face')[:,1].min()/height))
sleeves=cloud('Rsleeve Lsleeve')
print('shoulders',100*np.ptp(sleeves[sleeves[:,1]>=.72*height,0])/height)
print('belt',100*np.mean(cloud('buckle')[:,1])/height)
print('knees',*[100*M['B_'+k+'_Calf'][1,3]/height for k in 'RL'])
print('stance',100*abs(M['B_L_Foot'][0,3]-M['B_R_Foot'][0,3])/height)
print('ankles along z',100*abs(M['B_L_Foot'][2,3]-M['B_R_Foot'][2,3])/height)
print('largest influences',max(np.count_nonzero(g.acc(p['attributes']['WEIGHTS_0']),axis=1).max() for p in g.j['meshes'][0]['primitives']))
textured=bool(g.j.get('images'))
assert all(('TEXCOORD_0' in p['attributes'])==textured for p in g.j['meshes'][0]['primitives'])
print('UVs and images',textured)
peak=[]
expected={'Standing':1.8,'Walking':1.,'Jog':.7,'Attack':1.5,'Fidget':2.5,'Hit':.625,'Death':1.2,'Dead':1.}
assert set(expected)=={a['name'] for a in g.j['animations']}
for c,l in expected.items():
    t,w=g.world(c)
    assert abs(t[-1]-l)<1e-6
    pre=frame(c,0)[0];post=frame(c,1)[0]
    if c=='Death':
        assert np.allclose(pre,v,atol=1e-6)
        assert np.allclose(post,frame('Dead',0)[0],atol=1e-6)
    else:assert np.allclose(pre,post,atol=1e-6)
    if c in ['Hit','Fidget','Attack']:assert np.allclose(pre,v,atol=1e-6)
    rec=list(csv.DictReader((R/(c+'.csv')).open()))
    floor=[min(float(row[k]) for k in set(parts)) for row in rec]
    print(c,len(t),'min mm',min(floor), 'max support gap mm',max(floor))
    assert min(floor)>=-.01, (c,min(floor))
    if c in ('Standing','Fidget','Hit','Attack','Death'):
        for s in 'RL':
            foot=w['B_'+s+'_Foot'][:,:3,3]
            mask=np.array([float(row[s+'sole'])<1. for row in rec])
            fixed=mask[:-1]&mask[1:]
            if not fixed.any():
                print(' ',s,'no consecutive planted keys')
                continue
            print(' ',s,'planted max step mm',round(float(np.linalg.norm(np.diff(foot,axis=0)[fixed],axis=1).max()*1000),4))
    if c=='Dead':
        print('club at rest mm',rec[-1]['club'])
        assert 0<=float(rec[-1]['club'])<=1
    if c=='Attack':
        speed=[]
        for k in ['B_Pelvis','B_Spine2','B_R_UpperArm','B_R_Forearm','Sword']:
            q=w[k][:,:3,:3]
            s=Rot.from_matrix(q[1:]@q[:-1].transpose(0,2,1)).magnitude()*180/np.pi*30
            speed.append(int(np.argmax(s))+1)
            print(k,speed[-1],float(t[speed[-1]]),round(max(s),2))
        print('sequence',speed)
        assert all(i<j for i,j in zip(speed,speed[1:]))
        p=np.array([[float(r[k]) for k in 'xyz'] for r in rec])
        a=np.linalg.norm(np.diff(p,axis=0),axis=1)*30
        print('tip peak',np.argmax(a)+1,max(a),'m/s',p[np.argmax(a)+1])
        assert np.argmax(a)+1==20
        print('step',np.ptp(w['B_L_Foot'][:,:3,3],0))
print('duration, clip seams and hit time verified')
