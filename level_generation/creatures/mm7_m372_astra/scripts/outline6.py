"""Calibrated below-shoulder arm silhouettes of both Standing models, in the four sleeve cameras."""
from bind import *
from company import Glb,Model
from review import camera,clay,out
from PIL import Image,ImageDraw,ImageFont
import json

angles=[0,180,-90,90]
labels=['Front','Back','Right','Left']
dest=out/'s6'
old=Model(Glb(work/'s6/backup/mm7_m372.glb'))
pose=old.world(old.sample('Standing',0))
v,t=next(iter(old.skinned_positions(pose)))
v=v@C.T*1000
p=old.primitives[0]
arm=np.array([any(word in old.glb.json['nodes'][i]['name'] for word in
    ('UpperArm','Forearm','Hand','Finger','Thumb','Index','Middle','Ring','Pinky','Sleeve_')) for i in old.joints])
support=(p['weights']*arm[p['joints']]).sum(1)
old_tri=t[support[t].mean(1)>.5]
new_arm=[k[:2] in ('L ','R ') and k[2:] not in ('Clavicle','Thigh','Calf','Foot','Toe0') for k in keys]
new_tri=T[W[:,new_arm].sum(1)[T].mean(1)>.5]
def mask(points,tris,a,ss=2):
    # Clip both meshes on the same horizontal plane just below the shoulder caps.
    h,w=956*ss,508*ss
    q=(points-[0,0,855])@camera(a).T
    q[:,:2]=q[:,:2]*[1,-1]*.49*ss*3800/(3800-q[:,2:])+[w/2,h/2]
    q[:,2]=5-q[:,2]/1000
    data=np.ascontiguousarray(np.c_[q,points[:,2]][tris],np.float32)
    image=np.zeros((h,w),np.float32)
    z=np.full_like(image,20.)
    clay(w,h,image.ctypes.data,z.ctypes.data,len(tris),data.ctypes.data)
    return (image>0)&(image<1325)

def width(points,tris,elbow):
    a=points[tris].reshape(-1,3)
    b=points[np.roll(tris,1,1)].reshape(-1,3)
    z=elbow[2]
    up=(a[:,2]<=z)&(b[:,2]>z)&(a[:,0]*elbow[0]>0)
    k=(z-a[up,2])/(b[up,2]-a[up,2])
    return np.ptp(a[up,:2]+(b[up,:2]-a[up,:2])*k[:,None],axis=0)

reference=[mask(v,old_tri,a) for a in angles]
def audit(points,x,save=False):
    page=Image.new('RGB',(2072,742),'#131f2a')
    draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',22)
    scores={}
    widths={}
    for i,(a,label,left) in enumerate(zip(angles,labels,reference)):
        right=mask(points,new_tri,a)
        score=float(np.sum(left&right)/np.sum(left|right))
        scores[label]=score
        if save:
            cols=np.array([[27,40,52],[244,154,66],[48,183,211],[225,237,221]],np.uint8)
            pic=Image.fromarray(cols[left.astype(int)+2*right]).resize((508,956),Image.Resampling.LANCZOS)
            page.paste(pic.crop((0,160,508,818)),(8+i*516,66))
            draw.text((22+i*516,22),f'{label}     IoU  {score:.4f}',font=font,fill='#edf3f1')
    for d,s in sides:
        j=old.joints[[old.glb.json['nodes'][k]['name'] for k in old.joints].index('FHP '+d+' Forearm')]
        before=width(v,old_tri,pose[j,:3,3]@C.T*1000)
        after=width(points,new_tri,x[keys.index(d+' Forearm')])
        widths[d]=dict(old_mm=before.tolist(),new_mm=after.tolist(),change_pct=(100*(after/before-1)).tolist())
    if save:
        for i,(label,col) in enumerate([('Old only','#f49a42'),('New only','#30b7d3'),('Both','#e1eddd')]):
            draw.text((795+180*i,662),label,font=font,fill=col)
        page.save(dest/'outline.png')
        (dest/'outline.json').write_text(json.dumps(dict(iou=scores,elbow_xy=widths),indent=2)+'\n')
        assert min(scores.values())>=.80,scores
        assert max(abs(p) for rec in widths.values() for p in rec['change_pct'])<=15,widths
    return scores,widths

if __name__=='__main__':
    from level_view import glb,geometry,group,colors,looks,View
    model=Model(glb)
    world=model.world(model.sample('Standing',0))
    joints=world[model.joints,:3,3]@C.T*1000
    g=geometry(0)
    xyz=np.zeros_like(V)
    # Merge UV splits by the verified LOD0 corner order, retaining the exported skin deformation.
    for index in range(2):
        xyz[T[group==index]]=g['pose'][g['T'][g['group']==index]]
    assert np.max(abs(xyz-skin(joints,C@(world[model.joints]@model.inverse_binds)[:,:3,:3]@C.T)))<.01
    print(audit(xyz,joints,True))
    # Compare identical maps and variant ramps on the two actual animated shapes.
    ref=Glb(work/'s5/orig/mm7_m372_astra.glb')
    views=[]
    for d,s in sides:
        for label,yaw in [('outer',-70),('lining',63)]:
            for title,source in [('4B',geometry(0,glb=ref)),('S6',g)]:
                faces=source['T']
                sel=(source['group']==0)&(source['pose'][faces,0].mean(1)*s>0)
                region=tags[group==0]
                sel[source['group']==0]&=np.isin(region,['Sleeve','Lining','Hand','Arm','Nail'])
                strip=source['pose'][faces[sel]]
                centre=(strip.min((0,1))+strip.max((0,1)))/2
                centre[2]=833
                subset={key:(val[sel] if key in ['T','normal','tags','group','uv'] else val)
                        for key,val in source.items()}
                angle=s*yaw
                if label=='lining':
                    lining=(region[np.flatnonzero(sel)]=='Lining')
                    def coverage(a):
                        view=View(130,250,.33,1000,centre,a,**subset)
                        return lining[view.face].sum()
                    angle=max(range(-180,180,15),key=coverage)
                views.append((f'{d}   {label}   /   {title}',View(274,510,.67,1000,centre,angle,**subset)))
    sheet=Image.new('RGB',(2340,3210),'#14202d')
    draw=ImageDraw.Draw(sheet)
    for i,(label,view) in enumerate(views):draw.text((119+278*i,18),label,font=ImageFont.truetype('DejaVuSans-Bold.ttf',20))
    for row,tier in enumerate(looks):
        maps=colors(0,row)
        draw.text((12,255+522*row),tier[-2:].upper(),font=ImageFont.truetype('DejaVuSans-Bold.ttf',26))
        for col,(_,view) in enumerate(views):
            sheet.paste(view.render(maps),(106+278*col,58+522*row))
    sheet.save(dest/'bell_paint.png')
