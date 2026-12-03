from common import *
from PIL import Image,ImageDraw
m=Model(Glb(DONOR));names=[n['name'] for n in m.glb.json['nodes']]
clips=['stand','walk','run','Hattack1','Hattack2','wince1','fidget1','fidget2','die1']
canvas=Image.new('RGB',(960,len(clips)*110),'#293037');draw=ImageDraw.Draw(canvas)
view=unit(np.array([-.45,.11,.88]));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
for row,clip in enumerate(clips):
    d=max(m.clip_times(clip));draw.text((3,110*row+6),clip,fill='white')
    for col,u in enumerate([0,.20,.34,.50,.70,.97]):
        w=m.world(m.sample(clip,d*u));v=[];ii=[];offset=0
        for pts,faces in m.skinned_positions(w):v.append(pts);ii.append(faces+offset);offset+=len(pts)
        pts=np.concatenate(v);f=np.concatenate(ii);mid=(pts.min(0)+pts.max(0))/2;xy=np.stack([(pts-mid)@right,-(pts-mid)@up],axis=1)*30+[118+col*148,110*row+55]
        norm=unit(np.cross(pts[f[:,1]]-pts[f[:,0]],pts[f[:,2]]-pts[f[:,0]]));light=np.clip(.37+.62*abs(norm@unit(np.array([-.27,.8,.55]))),0,1)
        for i in np.argsort((pts@view)[f].mean(1)):draw.polygon([tuple(pt) for pt in xy[f[i]]],fill=tuple((np.array([168,136,119])*light[i]).astype(int)))
        for s,c in [('R','#ffb04e'),('L','#65cec9')]:
            hand=w[names.index('Bip01 '+s+' Hand'),:3,3]-mid;x,y=np.array([hand@right,-hand@up])*30+[118+col*148,110*row+55];draw.ellipse((x-2,y-2,x+2,y+2),fill=c)
canvas.save(ROOT/'review/donor-poses.jpg',quality=91)
