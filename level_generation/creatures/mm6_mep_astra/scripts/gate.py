"""Calibrated projections, alpha comparisons and feature overlays."""
from clay import *
from scipy import ndimage
import json
s=np.load(work/'surface.npz')
v,t,tags,n=[s[k] for k in ('v','tri','tags','n')]
v/=1000
stats=json.loads((work/'mesh.json').read_text())
marks=stats['landmark_vertices']
tone=np.array([dict(Face=.91,Ear=.88,Hand=.9,Arm=.9,Neck=.9,Eye=1.09,Lash=.54,Pupil=.13,Iris=.36,Limbus=.25,
    Lip=.73,Brow=1.16,Beard=1.09,Moustache=1.18,Hair=1.08,Wrap=1.04,Button=.58,Coat=1.04,Fold=1.12,Shirt=1.08,Neckline=.89,Sash=.74,Tie=.71,
    Trousers=.87,Roll=.88,Strap=.6,Sole=.49,Foot=.91,Shin=.9).get(k,1.) for k in tags])
# Share neutral values at the beard and hair roots. Preserve the eye, lip and brow boundaries.
clay_tone=np.repeat(tone[:,None],3,1)
roots=np.isin(tags,['Face','Beard','Hair','Moustache','Ear','Neck'])
ix=t[roots].ravel()
mean=np.bincount(ix,clay_tone[roots].ravel())/np.maximum(np.bincount(ix),1)
clay_tone[roots]=mean[t[roots]]
def moved_normals(q,sel):
    corners=n[sel]
    if q is not v:
        # Transport the master split normals with each moved triangle.
        def frames(pos):
            a,b,c=pos[t[sel]].transpose(1,0,2)
            x=norm(b-a)
            z=norm(np.cross(x,c-a))
            return np.stack((x,np.cross(z,x),z),axis=1)
        moved=(corners@frames(v).transpose(0,2,1))@frames(q)
        # Keep each smooth fan joined when the adjacent triangles rotate by different amounts.
        indices=np.column_stack((t[sel].ravel(),corners.reshape(-1,3).round(4)))
        groups=np.unique(indices,axis=0,return_inverse=True)[1].ravel()
        summed=np.zeros((groups.max()+1,3))
        np.add.at(summed,groups,moved.reshape(-1,3))
        corners=norm(summed)[groups].reshape(corners.shape)
    return corners
def picture(size,cam,q=v,sel=None,aa=2):
    if sel is None:sel=slice(None)
    return render(q,t[sel],size,cam,clay_tone[sel],moved_normals(q,sel),aa)
def source(i):
    path=next((P/'references_hd').glob('%02d_*.png'%i))
    im=Image.open(path)
    mask=np.array(im.getchannel('A'))>127
    labels,num=ndimage.label(mask)
    mask=labels==np.argmax(np.bincount(labels.flatten())[1:])+1
    im.putalpha(Image.fromarray(np.uint8(mask)*255))
    return im,mask
from stance import place
sec=json.loads((work/'sections.json').read_text())
neutral=[(-23.45,5.40,-.62,865.38,503.75,737.52,.033),(3.17,5.63,-.40,858.46,510.38,744.17,.052),
         (180.05,9.17,-.23,847.68,511.87,729.96,.027),(62.4,4.76,-1.47,836.05,524.30,727.45,.164),
         (-61.02,3.55,-.71,842.63,515.95,750.19,.163)]
bodies=[(-24.65,3.21,-1.17,856.10,506.11,742.14,.082),(-.60,8.66,-.30,862.69,510.22,738.47,.017),
        (179.93,7.33,-.1,846.66,511.90,731.64,.057),(67.64,5.47,-1.66,838.17,522.45,732.53,.128),
        (-65.52,2.79,-1.86,850.4,519.25,746.59,.141)]
stance=[[-3.28,-1.01,-3.71,-1.22,2.79,-.35,2.93,1.87,-1.19,1.95,-.56],
        [1.86,.85,1.18,-1.87,.21,.88,-.56,-7.19,5.31,-.04,.56],
        [.2,-.3,2.3,-1.76,-1.04,.96,.54,3.06,2.94,-.97,-.96],
        [5.47,-5.31,11.06,1.46,.26,1.22,1.1,-10.54,9.82,1.02,-2],
        [-.15,3.55,-8.38,-11.7,.57,-3.03,1.39,12.02,-3.48,2.97,-1.11]]
portraits={6:(-6.5,-2,3.73,640,42),7:(-36.5,.4,3.86,672,36),8:(84,-7,3.82,635,27),9:(181,2.4,3.67,625,46)}
def bodycam(i,settings=bodies):
    yaw,pitch,roll,k,cx,cy,iv=settings[i]
    _,axes=camera(1,1,0,1,yaw,pitch)
    l=np.radians(roll)
    axes=np.array([[np.cos(l),np.sin(l),0],[-np.sin(l),np.cos(l),0],[0,0,1]])@axes
    def project(p):
        x,y,z=((np.asarray(p)-[0,0,.849])@axes.T).T
        return np.stack((cx+k*x/(1-iv*z),cy-k*y/(1-iv*z),4-z),axis=-1)
    return project,axes
def headcam(i):
    yaw,pitch,scale,u,y=portraits[i]
    _,axes=camera(1254,1254,(0,0,0),1,yaw,pitch)
    at=np.array([0,-.027,1.696929])+axes[0]*(627-u)/scale*.001+axes[1]*(y-627)/scale*.001
    return camera(1254,1254,at,1.254/scale,yaw,pitch)

from measure import measure,features,widths

def iou(a,m):
    return round(float((m&a).sum()/(m|a).sum()),6)

def run(i,draft):
    im,m=source(i)
    body=i<5
    cam=bodycam(i) if body else headcam(i)
    vertices=place(v,sec,stance[i]) if body else v
    clay=picture(im.size,cam,vertices,aa=1 if draft else 2)
    a=np.asarray(clay)[:,:,3]>127
    height,points=measure(i,m,a,cam[0],vertices,marks,sec,v)
    # The busts have arbitrary cut lines around the jacket. Stop just above the shoulders.
    cut=im.height if body else {6:890,7:886,8:830,9:820}[i]
    m[cut:]=False
    a[cut:]=False
    score=iou(a,m)
    worst=max(points,key=lambda k:points[k]['percent'])
    result=dict(iou=score,master_height_px=height,cut_y=cut,count=len(points),worst=worst,
                max_pct=points[worst]['percent'],points=points)
    name='%02d'%i
    base=work if draft else out
    rendered=bg(clay)
    rendered.save(base/f'{name}.png')
    image=bg(im)
    blend=Image.blend(image,rendered,.5)
    delta=np.array(blend)
    delta[a&~m]=[57,213,218]
    delta[m&~a]=[248,95,89]
    delta=Image.fromarray(delta)
    delta.save(base/f'diff{name}.png')
    if not draft:
        blend.save(base/f'overlay{name}.png')
        annotated=features(image,rendered,points)
        annotated.save(base/f'features{name}.png')
        label=f'{name}    /    master     ·     clay     ·     '+('difference' if body else 'features')
        label+=f'         IoU {score:.4f}    /    {len(points)} marks    /    max {result["max_pct"]:.2f}%'
        size=(512,768) if body else (627,627)
        images=[image,rendered,delta if body else annotated]
        plate([(label,[im.resize(size,Image.Resampling.LANCZOS) for im in images])],base/f'pair{name}.png')
        if body:
            raw=picture(im.size,bodycam(i,neutral))
            result.update(neutral_iou=iou(np.array(raw.getchannel('A'))>127,m),angles=stance[i],
                          camera=bodies[i],neutral_camera=neutral[i])
            bg(raw).save(base/f'rest{name}.png')
        else:result.update(camera=portraits[i])
    print(i,score,result.get('neutral_iou',''),len(points),worst,result['max_pct'],flush=True)
    return result

if __name__=='__main__':
    draft='draft' in sys.argv
    scores={}
    for i in [0,1,2,3,4,6,7,8,9]:
        if not sys.argv[2:] or str(i) in sys.argv[2:]:scores[i]=run(i,draft)
    if not draft:
        stats.update(views=scores,skin_sections=widths(work,stats),
                     blend_sha256=hashlib.sha256((work/'mep_astra.blend').read_bytes()).hexdigest())
        (out/'gate.json').write_text(json.dumps(stats,indent=2))
        assert len(scores)==9
        for i,a in scores.items():
            assert a['count']>=30 and a['max_pct']<=(3 if i<5 else 2.5),i
            assert a['iou']>=(.90 if i<5 else .93),i
