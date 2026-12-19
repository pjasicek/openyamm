"""Audit the runtime levels with the same animated bones at every distance."""
from daylight import P, work, load, np, json
import os, subprocess, sys
from pathlib import Path
from grip import clearance

path=Path(os.environ.get('LOD_GATE_BODY',P/'export/mm6_cle.glb'))
staff=P/'export/mm6_cle_staff_astra.glb'
s6='s6' in sys.argv          # lighter far levels on the stage 5 motion
s5='s5' in sys.argv or s6
out=Path(os.environ['LOD_GATE_OUT']) if 'LOD_GATE_OUT' in os.environ else P/('review/s6/lods' if s6 else 'review/s5/lods' if s5 else 'review/lods')
out.mkdir(exist_ok=True)
checks=P.parent/'audit_mm678_20261111/lod_audit'
def audit(script,*args):
    return subprocess.check_output([sys.executable,checks/(script+'.py'),*args],text=True,
                                   env=dict(os.environ,LOD_STATIC_NO_SHADOW='1',PYTHONDONTWRITEBYTECODE='1'))
def aperture_midpoint(pts,t):
    # Section the actual gold at the centre of the opening, undoing the authored staff roll.
    aa=np.radians(30.363)
    v=pts@np.array([np.cos(aa),0,np.sin(aa)])
    a,b=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])).T
    good=(v[a]*v[b]<=0)&(abs(v[a]-v[b])>1.e-5)
    a,b=a[good],b[good]
    h=pts[a,1]+(pts[b,1]-pts[a,1])*(v[a]/(v[a]-v[b]))
    lo,hi=h[h<470.5].max(),h[h>470.5].min()
    assert hi-lo>45
    return .5*(lo+hi)

if __name__=='__main__':
    shadow=json.loads(audit('shadow_check','110',path))
    static=json.loads(audit('lod_static',path))
    for k,data in [('static',static),('shadow',shadow)]:
        (out/(k+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    if not s5:(out/'fine.tsv').write_text(audit('fine_score',work/'locked/cleric_audit'))
    tris=static['tris']
    assert tris==static['shadow_tris'] and tris[:2]==[12000,6478]
    assert tris[2]<=2000 and tris[3]<=1100 if s6 else tris[2:]==[4194,2396]
    for level in ('2','3'):
        body,head=static['levels'][level]['prims']
        assert body['mask_mode']=='RGBA' and body['ramps_match']
        assert all(p['own_maps'] and not p.get('variant_issues') for p in (body,head))
    data=np.load(work/('s5/actions.npz' if s5 else 'motion.npz'))
    labels=list(data['names'])
    levels=[]
    result=[]
    sockets=['Staff','Socket_Staff_Head','Socket_Palm_R','Head']
    for i in range(4):
        g,m,w,mesh=load(path,i)
        names=[n['name'] for n in g.json['nodes']]
        ids=[names.index(k) for k in sockets]
        if i:
            assert names==node_names and np.array_equal(m.joints,levels[0][0].joints)
        else:
            node_names=names
        left=np.array([names[j].startswith(('LeftHand','LeftIndex','LeftMiddle','LeftRing','LeftPinky','LeftThumb'))
                       for j in m.joints])
        skin=m.primitives[0]
        use=(left[skin['joints']]*skin['weights']).sum(1)>.75
        v,tri=m.skinned_positions(w)[0]
        hand=tri[use[tri].all(1)]
        pole,rod,r,_=load(staff,i)
        a,t=rod.skinned_positions(r)[0]
        a=a*1000
        stats=dict(staff_extents_mm=[a[:,1].min(),a[:,1].max()],ring_center_mm=aperture_midpoint(a,t),
                   hand_faces=len(hand),min_clearance_mm=100,max_angular_gap=0,head_top_mm=0)
        levels.append((m,hand))
        result.append(stats)
    err=0
    frames=0
    base=levels[0][0]
    for name in base.clips:
        expected=data[name+'X'][:,[labels.index(s) for s in sockets]][:,:,[0,2,1]]*[1,1,-1]
        for j,time in enumerate(base.clip_times(name)):
            w=base.world(base.sample(name,time))
            frames+=1
            err=max(err,np.linalg.norm(w[ids,:3,3]-expected[j],axis=1).max()*1000)
            s=w[ids[0]]
            for i,((m,hand),stats) in enumerate(zip(levels,result)):
                (v,_),(head,_)=m.skinned_positions(w)
                if i==0:top=head[:,1].max()
                stats['head_top_mm']=max(stats['head_top_mm'],abs(top-head[:,1].max())*1000)
                local=(v-s[:3,3])@s[:3,:3]*1000
                pts=local[np.unique(hand)]
                x,y,z=pts.T
                near=(np.hypot(x,z)<40)&(abs(y)<45)
                az=np.sort(np.rad2deg(np.arctan2(x[near],z[near])))
                gap=np.diff(np.r_[az,az[0]+360]).max()
                stats['max_angular_gap']=max(stats['max_angular_gap'],gap)
                q=local[:,[1,0,2]]+[0,-15.5125-15.06,94]
                dist=clearance(q,hand,15.5125).min()
                stats['min_clearance_mm']=min(dist,stats['min_clearance_mm'])
    report=dict(frames=frames,max_socket_error_mm=err,levels=result)
    print(json.dumps(report,indent=2,default=float))
    (out/'motion.json').write_text(json.dumps(report,indent=2,default=float)+'\n')
    assert frames==727 and err<.01 and min(r['min_clearance_mm'] for r in result)>0
    assert max(abs(r['ring_center_mm']-470.5) for r in result)<.01
    assert max(r['max_angular_gap'] for r in result)<75
    assert max(r['head_top_mm'] for r in result)<5
