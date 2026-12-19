"""Audit package at source and delivery rates, including decoded video frames."""
from poses import *
import subprocess
from review import stats
from tailoring import rays
from review import camera
assert len(T)==12000 and len(names)==110
assert not stats['inconsistent'] and not stats['reversed_triangles']
assert stats['intersection_pairs']==0 and stats['nonmanifold_edges']==0
for tag,d in stats['dihedral'].items():assert d['maximum_deg']<=35,tag
def corner(ids,axes):
    vec=unit(np.diff(V[ids][:,axes],axis=0))
    return np.degrees(np.arccos(np.clip((vec[1:]*vec[:-1]).sum(1),-1,1))).max()
a=np.array(section['arch'])
curve=np.r_[a[0,::-1,1],a[1,1:,1]]
arch=corner(curve,[0,2])
shoulder=max(corner(ids[0],[0,1,2]) for ids in section['rails'])
assert arch<15 and shoulder<25
print('Arch segments',len(curve)-1,'maximum projected turn',arch,'shoulder max 3D turn',shoulder)
for cam,suffix in [(80.04,''),(-79.586,'_R')]:
    q,rot=camera(V,cam,(0,0,1.52))
    p=q*[3000,-3000,-1]+[600,600,6]
    visible=rays(p,(1200,1200))
    for label in ('brow_end','outer','jaw'):
        x,y=np.round(p[stats['landmark_vertices'][label+suffix],:2]).astype(int)
        assert visible[y,x]=='Face',label
        print(cam,label,visible[y,x],np.unique(visible[y-5:y+6,x-5:x+6]))
data=np.load(w/'motion.npz')
d=json.loads((folder/'contacts.json').read_text())
assert len(d)==9 and data['weights'].shape==(len(V),len(names))
assert np.allclose(data['weights'],W)
model=Model(Glb(w/'stage2_candidate.glb'))
assert len(model.glb.json['animations'])==len(roles)
assert not any('TEXCOORD_0' in prim['attributes'] for m in model.glb.json['meshes'] for prim in m['primitives'])
assert 'PASSED' in (folder/'gait.txt').read_text()
wr=(folder/'wrist.txt').read_text()
assert wr.count('GATE ')==wr.count(' ok 0/')==18 and 'FAIL' not in wr
assert np.allclose(data['DeathX'][-1],data['DeadX'][0])
assert np.allclose(np.diff(data['DeathX'][18:35,0,2],2)*3600,-9.81,atol=.02)
assert np.allclose(np.ptp(data['StandingX'][:,[0,3,7,5]],axis=0)*1000,
                   [[13,0,0],[0,7,0],[0,3,2],[0,10,0]],atol=.01)
assert np.count_nonzero(W,axis=1).max()<=4 and np.allclose(W.sum(1),1)
for k,mm in [('Standing',7),('Attack',148),('Cast',139),('Hit',91)]:
    path=readclip(k)[:,coat[1,-1],1].mean(1)
    assert abs(np.ptp(path)*1000-mm)<.1
    assert np.abs(np.diff(path)).sum()<=2*np.ptp(path)+.0001
fall=readclip('Death')
assert np.max(fall[:,part('Leg','Boot','Heel','Sole'),2].min(1))<.003
print('knee, hand, chest, hood at landing (mm)',
      [round(float(fall[f,part(k),2].min()*1000),2) for f,k in [(34,'Leg'),(47,'Hand'),(54,'Bodice'),(54,'Hood')]])
shots=[]
for k in [*roles,'Turntable']:
    if k!='Turntable':
        expected=2*roles[k][-1]
        assert len(d[k])==expected+1
        assert abs(float(model.clip_times(k)[-1])*60-expected)<1e-4
        v=readclip(k)
        assert np.isfinite(v).all() and v[:,:,2].min()>-.02
        if k!='Death':assert np.allclose(v[0],v[-1],atol=.00001)
        labels={tag for f in d[k] for tag in f['hits']}
        assert not labels, (k,labels)
        if k in ('Walking','Jog'):
            gap=max(max(f['thigh']) for f in d[k])
            print(k,'panel lining maximum clearance (mm)',round(gap,2))
            assert gap<=50,k
        assert max(max(f['seat']) for f in d[k])<=15,k
        print(k,'highest gap mm',round(max(max(f['seat']) for f in d[k]),2),'contact frames',
              {tag:sum(tag in f['hits'] for f in d[k]) for tag in sorted(labels)})
    else:expected=180
    path=folder/(k+'.mp4')
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path],timeout=10))['streams'][0]
    assert int(meta['nb_frames'])==expected and meta['avg_frame_rate']=='60/1'
    frame={'Walking':8,'Hit':8,'Cast':50,'Attack':42,'Death':49,'Turntable':55}.get(k,expected//2)
    raw=subprocess.check_output(['ffmpeg','-xerror','-v','error','-threads','2','-i',path,'-vf',f'select=eq(n\\,{frame})',
                                 '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],timeout=45)
    assert len(raw)==640*512*3
    shots.append(Image.frombytes('RGB',(640,512),raw))
for j in range(0,len(shots),4):mosaic(shots[j:j+4],2,'../work/video'+str(j))
for name in [*roles,'arms','coverage','boots_5m','Dead_views','Death_views','look','aim']:
    with Image.open(folder/(name+'.png')) as im:im.verify()
print('Validated',len(shots),'MP4 streams')
