"""Stage 1 measurements on the triangulated Blender master and its disposable pose tests."""
from review import *
from smooth import groups
import fairing
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist

def read(name):return json.loads((work/(name+'.json')).read_text())

def components(cut=()):
    a,b=T.ravel(),np.roll(T,1,1).ravel()
    mask=~(np.isin(a,cut)|np.isin(b,cut))
    graph=coo_matrix((np.ones(mask.sum()),(a[mask],b[mask])),shape=(len(V),len(V)))
    return connected_components(graph,directed=False)[1]

def fingers():
    paths=sections['paths']
    labels=components([i for path in paths for i in path[0]])
    ids=[];sizes=[];lengths=[];gaps=[]
    for path in paths:
        tip=path[-1]
        i=labels[tip[0]]
        ids.append(i)
        sizes.append(int((labels==i).sum()))
        assert np.all(labels[tip]==i) and 24<=sizes[-1]<=100
        centers=np.array([V[r].mean(0) for r in path])
        lengths.append(np.linalg.norm(np.diff(centers,axis=0),axis=1).sum())
    assert len(set(ids))==10
    for side in [paths[:5],paths[5:]]:
        gaps.append([round(cdist(V[a[-1]],V[b[-1]]).min(),2) for a,b in zip(side,side[1:])])
    lengths=np.array(lengths).reshape(2,5)
    ratios=lengths/lengths[:,2:3]
    assert np.min(gaps)>0 and np.abs(ratios-[.8244,.9071,1,.9415,.7684]).max()<.05
    return dict(distinct_branches=len(set(ids)),branch_vertices=sizes,lengths_mm=lengths.round(2).tolist(),
                ratios=ratios.round(4).tolist(),tip_vertex_gaps_mm=gaps)

def jaw():
    pd=np.linalg.norm(V[marks['eye']]-V[marks['eye_R']])
    data={}
    for dz in [-10,0,10,20,30,40,45,50,55,60]:
        z=V[marks['nose'],2]-dz
        seg=[]
        for tri in V[T[np.isin(tags,['Face','Lip','Nostril'])]]:
            if tri[:,2].min()>z or tri[:,2].max()<=z:continue
            cut=[]
            for a,b in zip(tri,np.roll(tri,1,axis=0)):
                if (a[2]<=z)!=(b[2]<=z):cut.append(a+(z-a[2])/(b[2]-a[2])*(b-a))
            seg.append(cut)
        if not seg:continue
        row=np.array(seg)
        front=row[:,:,1].min()
        widths=[]
        for depth in (40,55,70):
            y=front+depth
            # Maximum skin extent up to this depth includes a jaw ending short of the plane.
            x=list(abs(row[:,:,0][row[:,:,1]<=y]))
            for a,b in row:
                if (a[1]<=y)!=(b[1]<=y):x.append(abs(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0])))
            widths.append(max(x))
        data[dz]=dict(half_mm=np.round(widths,2).tolist(),half_pd=np.round(widths/pd,3).tolist(),
            visible_depth_mm=round(row[:,:,1].max()-front,2))
    return dict(pd_mm=pd,sections=data)


def palette():
    repo=P.parents[2]
    bmp=np.array(Image.open(repo/'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m372sa0.bmp'))
    pal=np.array([np.frombuffer((repo/f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768],dtype=np.uint8).reshape(256,3) for j in range(373,379)])
    pixels={'gown':bmp[137:231,121:139],'veil':bmp[79:85,122:138],'hair':bmp[46:53,123:135],
        'lining':bmp[169:188,160:163],'bead_highlights':bmp[[92,93,92,93],[125,126,131,131]],
        'bead_shadows':bmp[[92,92,93,93],[127,128,128,132]]}
    native=Image.open(out/'inputs/native_tiers.png')
    data={}
    for i,name in enumerate(['aa','ab','ac','ba','bb','bc']):
        for x,y in [(128,50),(125,92),(132,93),(129,80),(132,155)]:
            assert tuple(pal[i,bmp[y,x]])==native.getpixel((768*i+x*3,30+3*y))
        data[name]={k:np.median(pal[i,row[row>0]],axis=0).round().astype(int).tolist() for k,row in pixels.items()}
    return data

def proportions():
    def share(crown,chin,collar,foot):
        h=foot-crown
        return dict(head_pct=round(100*(chin-crown)/h,3),neck_pct=round(100*(collar-chin)/h,3))
    return dict(master=share(20,203,326,1504),sprite=share(159,259,310,797),
                mesh=share(V[:,2].max(),V[marks['chin'],2],V[sections['collar_gems'][14],2].mean(),0))

def revision(hang):
    from scipy.spatial import ConvexHull
    from scipy.signal import find_peaks
    def height(a):return V[marks[a],2]
    corners=[abs(height(k)-height('seam')) for k in ('corner','corner_R')]
    aperture=height('lid_top')-height('lid_low')
    temple=V[T[tags=='Hair'],2].min()-max(height('outer'),height('outer_R'))
    edge=V[sections['fringe']]
    forehead=V[sections['forehead']]
    edge=edge[edge[:,0]<=forehead[-1,0]]
    d=np.diff(forehead,axis=0)
    diff=edge[:,None]-forehead[:-1]
    distance=((diff*d).sum(2)/(d*d).sum(1)).clip(0,1)
    fringe=np.linalg.norm(diff-distance[:,:,None]*d,axis=2).min(1)
    # Exact radius bounds of each orthographic polygon, including the minima between vertices.
    samples=[]
    for gem in sections['jewels'][1:56]:
        xyz=V[gem]-V[gem].mean(0)
        assert len(gem)==(26 if gem[0] in T[tags=="Bead"] else 18)
        for axis in (camera(0),camera(90),camera(180),camera(270),camera(0,90),camera(0,-90)):
            q=xyz@axis[:2].T
            outer=np.linalg.norm(q,axis=1).max()
            inner=-ConvexHull(q).equations[:,2].max()
            samples.append(100*(outer-inner)/(outer+inner))
    def section(v,parts,z):
        tri=T[np.isin(tags,parts)]
        a,b=v[tri],v[np.roll(tri,1,1)]
        mask=(a[:,:,2]<z)!=(b[:,:,2]<z)
        a,b=a[mask],b[mask]
        return a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    # Remove the elliptical cut of the skirt. Count radial ridges and measure depth to adjacent troughs.
    def flutes(z):
        x,y,_=section(V,['Skirt'],z).T
        a=np.arctan2(x,-y)
        r=np.hypot(x,y)
        design=np.stack([np.ones_like(a),np.cos(a),np.sin(a),np.cos(2*a),np.sin(2*a)],axis=1)
        residual=r-design@np.linalg.lstsq(design,r,rcond=None)[0]
        wave=np.interp(np.linspace(-np.pi,np.pi,720,endpoint=False),a,residual,period=2*np.pi)
        peaks=find_peaks(np.tile(wave,3),prominence=6,distance=45)[0]
        peaks=peaks[(peaks>=720)&(peaks<1440)]-720
        minima=[np.take(wave,np.arange(i,j),mode='wrap').min() for i,j in zip(peaks,[*peaks[1:],peaks[0]+720])]
        return (wave[peaks]-.5*(np.array(minima)+np.roll(minima,1))).round(2).tolist()
    hood=sections['hood']
    profile=-np.array([V[r[len(r)//2],1] for r in hood[:19]])
    peaks=find_peaks(profile,prominence=8)[0]
    depths=profile[peaks]-profile[[6,12,12]]
    def gaps(z):
        # Front projection of both sides, from the hanging tip up to the hip.
        def outline(tag):
            x=section(hang,[tag],z)[:,0]
            return np.array([x[x>0].min(),-x[x<0].max()] if tag=='Lining' else [x.max(),-x.min()])
        lining=outline('Lining')
        return [lining-outline(tag) for tag in ['Skirt','Stocking']]
    lining=hang[np.unique(T[tags=='Lining'])]
    start=int(max(lining[lining[:,0]*s>0,2].min() for s in (-1,1)))+1
    dressed,bare=np.array([gaps(z) for z in range(start,960)]).transpose(1,0,2)
    rim=np.intersect1d(T[tags=='Skin'],T[tags=='Bodice'])
    scoop=V[rim,2].min()
    bead=V[sections['collar_gems'][14],2].mean()
    assert len(np.intersect1d(T[tags=='Neck'],T[tags=='Skin']))==24
    cover=[50*(1-(height('lid_top'+suffix)-height('eye'+suffix))/6.04) for suffix in ('','_R')]
    sag=[]
    for j in (4,9,16):
        r=hood[j];n=len(r)//2
        ends=[V[r[n-q],2] for q in (-6,6)]
        sag.append(np.mean(ends)-V[r[n],2])
    return dict(iris_cover_pct=cover,cowl_sag_mm=sag,corners_mm=corners,opening_mm=aperture,temple_above_mm=temple,
                scoop_drop_mm=1339.410-scoop,necklace_offset_mm=bead-scoop,
                fringe_depth_mm=fringe.round(2).tolist(),fringe_uneven_mm=np.ptp(edge[:,2]),
                bead_max_pct=max(samples),bead_views=len(samples),cowl_peaks_mm=profile[peaks].round(2).tolist(),
                cowl_depths_mm=depths.round(2).tolist(),flutes_300_mm=flutes(300),flutes_50_mm=flutes(50),flutes_600_mm=flutes(600),
                mouth_span_mm=np.ptp(V[sections['bell'][3],1]),
                bell_max_visible_gap_mm=dressed.max(0).round(2).tolist(),
                bell_nearest_thigh_mm=bare.min(0).round(2).tolist())

def check(rigged=False):
    gate=read('mesh')
    assert gate['triangles']==len(T)<=12000 and len(np.unique(np.sort(T,1),axis=0))==len(T)
    assert not any(gate[k] for k in ['nonmanifold_edges','nonmanifold_vertices','inconsistent','loose',
                                      'zero_area','hidden_flags'])
    comp=components()
    a,b,c=V[T].transpose(1,0,2)
    shells=comp[T[:,0]]
    volumes=np.bincount(shells,weights=(a*np.cross(b,c)).sum(1)/6)
    assert np.all(volumes>0)
    gate['closed_shells']=len(volumes)
    i,j=np.load(work/'hits.npy').T
    gate['self_intersections']=int((shells[i]==shells[j]).sum())
    assert gate['self_intersections']==0
    gate['between_shell_pairs']=len(i)
    gate['occluded_centroids']=sum(gate['hidden_centroids'].values())
    labels=groups(tags)
    pairs=fairing.pairs(V,T,labels,set(map(tuple,s['sharp'])))
    smooth=['Skin','Hair','Gown','Stocking','Shoe','Underskirt','Veil','Roll','Veil inside','Lining']
    gate['angles']=fairing.angles(V,T,{k:pairs[k] for k in smooth})
    assert all(r['over_35']==0 for r in gate['angles'].values())
    gate.update(fingers=fingers(),jaw=jaw(),proportions=proportions(),native_rgb=palette())
    gate['heights']=read('heights')
    gate['height_delta_pct']=100*(V[:,2].max()*.1029/gate['heights']['installed']['crown']-1)
    assert abs(gate['height_delta_pct'])<=1.5 and abs(V[:,2].min())<.01
    if rigged:
        # The eight actual actions and half-frame contacts supersede the disposable pose tests.
        from bind import skin
        rig=np.load(work/'motion.npz')
        hang=skin(1000*rig['StandingX'][0],rig['StandingR'][0])
        gate['motion']='s2/gates.json'
    else:
        gate['trials']=read('trials')
        assert len(gate['trials'])==16
        for pose,test in gate['trials'].items():
            assert test['rigid_error_mm']<.1
            i,j=np.load(work/(pose+'_hits.npy')).T
            test['self_intersections']=int((shells[i]==shells[j]).sum())
            assert test['self_intersections']==0,pose
            assert not any(set(k.split('/'))&set(['Arm','Hand','Nail','Shoe','Sole','Stocking','Lining']) for k in test['contacts'])
            assert not any(k in test['contacts'] for k in ['Face/Veil','Hair/Veil','Neck/Veil','Neck/Roll'])
        hang=np.load(work/'hang.npy')
    gate['standing_sleeve_point_mm']=hang[sections['bell'][3],2].min()
    assert abs(hang[:,2].min())<.01 and abs(gate['standing_sleeve_point_mm']-541)<25
    gate['iou']={key:r['iou'] for key,r in read('projection').items()}
    gate['landmarks']=read('landmarks')
    for i in [0,1,2,3,4,6,7,8,9,10]:
        score=gate['iou'][str(i)]
        if i in (1,2,3,4) and score<.90:
            # S2 explicitly turns the cuffs away from their original silhouette.
            gate.setdefault('original_body_iou_misses',[]).append(i)
            print('Below original 0.90 body IoU',i,score)
            if not rigged:raise AssertionError((i,score))
        if i in (6,7,8,10):assert score>=.93
        if i>=6:
            points=gate['landmarks'][str(i)]
            assert points['count']>=30 and points['max_pct']<=2.5
            if i in (6,7):
                lip=max(points['picks'][k]['error_px'] for k in ('corner_R','seam','corner'))
                points['lip_max_pct']=100*lip/(215*cameras[i][1])
                assert points['lip_max_pct']<=1
        for label in (['clay','overlay','features'] if i>=6 else ['clay','overlay']):
            with Image.open(out/f'{label}_{i:02}.png') as im:im.verify()
    r=gate['revision']=revision(hang)
    assert max(r['corners_mm'])<=.5 and all(15<=p<=25 for p in r["iris_cover_pct"])
    assert r['temple_above_mm']>=0 and 1<=r['fringe_uneven_mm']<=2
    assert all(0<d<=3 for d in r['fringe_depth_mm'])
    assert all(25<=d<=50 for d in r['cowl_sag_mm'])
    assert r['bead_views']==330 and r['bead_max_pct']<=4
    a,b,c=r['cowl_depths_mm']
    assert 15<=a and b>=1.25*a and 1.25*b<=c<=30
    for z in (50,300,600):
        folds=r[f'flutes_{z}_mm']
        assert 8<=len(folds)<=10 and all((40 if z==50 else 15)<=d<=60 for d in folds)
    if rigged:
        # The folded opening has its own four-view gate. Keep the old measurements visible.
        assert min(gate['iou']['2'],gate['iou']['4'])>=.86
        print('Original mouth ratio and inner wall clearance',r['mouth_span_mm']/216.416,r['bell_nearest_thigh_mm'])
    else:
        assert .7<=r['mouth_span_mm']/216.416<=.8
        assert max(r['bell_nearest_thigh_mm'])<=60
    if max(r['bell_max_visible_gap_mm'])>60:
        print('Above original 60 mm maximum projected skirt gap',r['bell_max_visible_gap_mm'])
        if not rigged:raise AssertionError(r['bell_max_visible_gap_mm'])
    assert 15<=r['scoop_drop_mm']<=20 and abs(r['necklace_offset_mm'])<=1
    pictures='face_three hem head_pairs body hands details close lineup'
    if not rigged:pictures+=' arms shoulders legs look_left look_right standing'
    for name in pictures.split():
        with Image.open(out/f'{name}.png') as im:im.verify()
    (out/('s2/shape.json' if rigged else 'gate.json')).write_text(json.dumps(gate,indent=2)+'\n')
    print('Shape checked',gate['triangles'],gate['closed_shells'],gate['iou'])

if __name__=='__main__':
    import sys
    check('--rigged' in sys.argv)
