"""STOP A film sheets. All views come from the exported indices, transforms and weights."""
from film import *
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
import json
from collections import Counter
import math
tags=g['parts'][g['part']]
def mask(*parts): return np.isin(tags,parts)[T].sum(1)>=2
def camera(v,angle,w,h,body,**opts):
    return pic(v,angle,w,h,[0,0,.864],1.832,m=body,**opts)
def turnaround(v):
    from PIL import ImageFilter
    overlays=[]
    row=[]
    pairs=[]
    small=[]
    for i,angle in enumerate([0,-45,-90,-135,-180]):
        sprite=Image.open(P.parent/f'mm7_m214/native/m214sa{i}.png').convert('RGBA')
        sprite=sprite.crop(sprite.getbbox())
        model=camera(v,angle,480,512,active,z=2)
        shape=render(v,angle,480,512,[0,0,.864],1.832,ss=2,black=True)
        inside=np.asarray(shape)<128
        lo,hi=np.where(inside)[0][[0,-1]]
        h=hi-lo+1
        spr=sprite.resize((round(sprite.width*h/sprite.height),h),Image.Resampling.NEAREST)
        rowcell=Image.new('RGB',(480,512),(88,88,88))
        rowcell.paste(spr,((480-spr.width)//2,lo),spr)
        if FINAL:
            alpha=np.zeros(inside.shape,bool)
            offset=(480-spr.width)//2
            alpha[lo:hi+1,offset:offset+spr.width]=np.asarray(spr)[:,:,3]>127
            # One registration per view, translation only. Maximize torso and leg overlap.
            def score(i):return (np.roll(alpha[80:413],i,axis=1)&inside[80:413]).sum()
            shift=max(range(-85,86),key=score)
            alpha=np.roll(alpha,shift,axis=1)
            edge=Image.fromarray(alpha.astype('uint8')*255)
            border=np.asarray(edge.filter(ImageFilter.MaxFilter(5)))>0
            border&=~alpha
            over=model.copy()
            over.paste((255,193,78),mask=Image.fromarray(border))
            overlays.append(over)
            print('sa',i,'shift',shift,'px, heights',np.ptp(np.where(inside)[0])+1,np.ptp(np.where(alpha)[0])+1)
        row.append(sheet([rowcell,model],1,mode='RGB'))
        pairs.extend([rowcell,model])
        for h in [200,96]:
            im=render(v,angle,h,h,[0,0,.864],1.832,ss=2,black=True)
            small.append(im.resize((200,200),Image.Resampling.NEAREST))
    if overlays: sheet(overlays,5).save(OUT/'outline.png')
    sheet(row,5,mode='RGB').save(OUT/'turnaround.png')
    if not FINAL:sheet(pairs,2,mode='RGB').save(OUT/'pairs.png')
    sheet(small,5).save(OUT/'silhouette.png')
    head=mask('Head','Neck','Chest','Collar','Arm.L','Arm.R')
    imgs=[]
    for az,el in [(0,0),(-38,0),(-90,0),(90,0),(180,0),(0,90)]:
        center=.5*(v[tags=='Head'].max(0)+v[tags=='Head'].min(0))
        imgs.append(pic(v,az,760,800,center,.284,el,m=head,z=2 if FINAL else 3))
    sheet(imgs,3).save(OUT/'head.png')
    sheet([pic(v,a,416,390,c,h,e,m=m) for a,c,h,e,m in
        [(-90,[-.11,.15,.36],.445,0,active),(38,[.12,0,.36],.445,0,active),
         (-30,[0,.025,.095],.46,30,active),(60,[0,.025,.095],.46,32,active),
         (-19,[0,0,1.2],.65,8,active),(-155,[0,.06,1.29],.73,7,active),
         (28,[0,-.01,.92],.52,10,active),(-159,[0,.01,.90],.50,5,active)]],4).save(OUT/'details.png')
def corner(v,J,i,yaw,pitch):
    delta=Rot.from_euler('zx',[yaw,0],degrees=True)*Rot.from_euler('x',-pitch,degrees=True)
    Q=Rot.from_rotvec(.5*delta.as_rotvec()).as_matrix()
    x=v[i].copy()
    a=J['B_Neck'][i,:,3]
    b=J['B_Head'][i,:,3]
    c=a+Q@(b-a)
    for k,j in [(3,'B_Neck'),(4,'B_Head')]:
        mat=J[j][i]@ib[k]
        pts=np.c_[V@C0,np.ones(len(V))]@mat.T
        turned=a+(pts-a)@Q.T
        if k==4: turned=c+(turned-c)@Q.T
        x+=(turned-pts)*W[:,k,None]
    return x,c
def traj(c,v,J):
    lines=[]
    A=J['Socket_Arrow_Release']
    d=A[:,:,2]
    off=np.degrees(np.arccos((-d[:,1]).clip(-1,1)))
    tip=A[:,:,3]+.416*J['Arrow'][:,:,2]
    bw=J['BowTop'][:,:,3]
    left,right=J['B_L_Hand'][:,:,3],J['B_R_Hand'][:,:,3]
    if c=='Attack':
        lines=['frame seconds visible off_deg pitch_deg yaw_deg socket_xyz tip_xyz forward_m_s tip_from_pelvis_m']
        for k,r in enumerate(A):
            q=[off[k],np.degrees(np.arcsin(d[k,2].clip(-1,1))),np.degrees(np.arctan2(d[k,0],-d[k,1])),*r[:,3],*tip[k],30*(tip[k-1,1]-tip[k,1]) if 11<k<=33 else 0,J["B_Pelvis"][k,1,3]-tip[k,1]]
            lines.append(f'{k} {k/30:.4f} {int(11<=k<=33)} '+' '.join(f'{x:.5f}' for x in q))
        (OUT/'aim.txt').write_text('\n'.join(lines)+'\n')
    im=Image.new('RGB',(940,390),'#20252a')
    if c=='Attack':
        for j in [0,1]:
            background=render(v[33],90*j,470,362,[0,0,(352-181)/146],362/146,ss=1)
            im.paste(background.point(lambda v: 19+.31*v).convert('RGB'),(470*j,0))
    draw=ImageDraw.Draw(im)
    for j in [0,1]:
        draw.text((470*j+9,8),c+'    '+['front','side'][j],fill='white')
        def pt(p):
            x,y,z=p
            return 470*j+235+(x if j==0 else y)*146,352-z*146
        for line,col,label,k0,k1 in [(left,'#8fbaf2','left',0,len(v)),(right,'#f3bb64','right',0,len(v)),(bw,'#a1ebbd','top tie',0,len(v)),(tip,'#fa7483','arrow',11,34 if c=='Attack' else 0)]:
            if k1<k0: continue
            pts=[pt(p) for p in line[k0:k1]]
            draw.line(pts,fill=col,width=1)
            for k,(x,y) in enumerate(pts,k0):
                r=5 if c=='Attack' and k==33 else 1.7
                draw.ellipse((x-r,y-r,x+r,y+r),fill=col,outline='white' if r>2 else col)
            draw.text((470*j+80+{'left':0,'right':80,'top tie':160,'arrow':240}[label],364),label,fill=col)
    return im
def fit(v,a,w=384,h=448,e=0):
    # Fit the projected silhouette, including the flexed bow and the flying nock.
    b=basis(a,e)
    q=v@b.T
    span=1.068*max(np.ptp(q[:,1]),np.ptp(q[:,0])*h/w)
    return pic(v,a,w,h,(q.max(0)+q.min(0))@b*.5,span,e,z=2)

def films(c,v,J):
    if FINAL:
        # Keep the shot readable before and after the instant of release.
        ids={'Attack':[0,6,10,13,16,19,21,24,26,28,30,31,32,33,34,35,36,37,39,41,44,47,50,53],
             'Death':[0,5,9,13,14,15,17,18,19,20,21,22,23,25,30,36],
             'Dead':[0,15,30]}.get(c,np.linspace(0,len(v)-1,8).round().astype(int).tolist())
        n=min(8,len(ids))
        imgs=[];labs=[]
        for start in range(0,len(ids),n):
            for az in (0,90):
                for i in ids[start:start+n]:
                    imgs.append(fit(v[i],az,395 if c in ('Death','Dead') else 257,332))
                    labs.append(f'{c} {i}')
        sheet(imgs,n,labs).save(OUT/f'{c}_full.png')
        if c=='Attack':
            imgs=[]
            for sd,az in [('R',-58),('L',58)]:
                for i in [10,19,31,33,35,41]:
                    k=J['B_'+sd+'_Hand'][i,:,3]
                    p=J['B_'+sd+'_Finger2'][i,:,3]
                    m=mask('Hand.'+sd,'Mail.'+sd,'Bow','String','Arrow.live','Arrows','Fletching')
                    imgs.append(pic(v[i],az,320,320,.55*k+.45*p,.315,15,m=m,z=2))
            sheet(imgs,6,[10,19,31,33,35,41]*2).save(OUT/'Attack_hands.png')
        return
    ids=np.linspace(0,len(v)-1,10).round().astype(int).tolist()
    if c=='Attack': ids=sorted(set(ids+[10,12,14,16,19,21,26,28,30,31,32,33,34,35,37,42]))
    if c in ('Jog','Running'): ids=sorted(set(ids+list(range(12,20))))
    if c=='Attack': ids=sorted(set(ids+[39,41,44,47]))
    if c=='Death': ids=sorted(set(ids+[13,14,15,17,18,19,21,22,23,25]))
    angles=[0,90]
    for part in ('full','hands'):
        imgs=[];labs=[]
        for i in ids:
            if part=='full':
                a=[fit(v[i],az,512 if c in ('Death','Dead') else 384) for az in angles]
                imgs.append(sheet(a,1))
            else:
                x=[]
                for sd,az in [('L',58),('R',-58)]:
                    k=J['B_'+sd+'_Hand'][i,:,3]
                    p=J['B_'+sd+'_Finger2'][i,:,3]
                    m=mask('Hand.'+sd,'Mail.'+sd,'Bow','String','Arrow.live','Arrows','Fletching')
                    x.extend(pic(v[i],aa,160,160,.55*k+.45*p,.315,e,m=m,z=2) for aa,e in [(az,15),(az+166,-15)])
                imgs.append(sheet(x,2))
            labs.append(f'{c} {i}')
        sheet(imgs,6 if c=='Attack' else 5,labs).save(OUT/f'{c}_{part}.png')
def inspect(c):
    v,J=frames(c)
    films(c,v,J)
    if c=='Standing':
        turnaround(v[0])
        imgs=[]
        for sd in ['R','L']:
            k=J['B_'+sd+'_Hand'][0,:,3]
            p=J['B_'+sd+'_Finger2'][0,:,3]
            for a,e in [(0,18),(92,10),(167,-18)]:
                imgs.append(pic(v[0],a,386,388,.48*k+.52*p,.28,e,m=mask('Hand.'+sd,'Mail.'+sd,'Bow','String'),z=3))
        sheet(imgs,3).save(OUT/'hands.png')
    if c=='Attack':
        back=[]
        for clip,i in [('Standing',0),('Attack',10),('Attack',33)]:
            x,K=frames(clip)
            origin=K['B_Spine1'][i,:,3]
            Q=K['B_Spine1'][i,:,:3]@g['R'][2].T
            local=(x[i]-origin)@Q+g['pos'][2]
            for a in (-108,180,118):
                back.append(pic(local,a,620,660,[-.06,.04,1.385],.81,5,z=2))
        sheet(back,3).save(OUT/'back.png')
        ids=[10,13,16,21,26,28,30,31,32,33,34,35]
        imgs=[pic(v[i],0,376,330,[-.14,0,1.49],1.08,z=2) for i in ids]
        sheet(imgs,4,ids).save(OUT/'victim.png')
        imgs=[pic(v[i],a,284,320,[-.078,.04,1.349],.75,z=2) for i in [9,20,28,33] for a in [-141,-81,0,68,146]]
        sheet(imgs,5).save(OUT/'shoulders.png')
    if c in ('Death','Dead'):
        sheet([fit(v[-1],a,760,620,e) for a,e in [(0,89),(-40,52),(85,6)]],3).save(OUT/'corpse.png')
        if c=='Death':
            images=[]
            for key,frame in zip('abcde',[18,20,22,26,36]):
                native=Image.open(P/'review/lead_native/death.png')
                x,y,w={'a':(0,24,423),'b':(429,0,387),'c':(822,51,555),'d':(1383,153,624),'e':(2013,150,630)}[key]
                tile=Image.new('RGB',(660,410),(89,89,89))
                tile.paste(native.crop((x,y,x+w,330)),((660-w)//2,50+y//2))
                images.extend([tile,fit(v[frame],0,660,410)])
            sheet(images,2,mode='RGB').save(OUT/'death_pairs.png')
    else:
        i={'Standing':0,'Attack':32,'Hit':5,'Fidget':25,'Walk2':15,'Walking':15,'Jog':5,'Running':5}[c]
        for y,p in [(-30,-15),(-30,15),(30,-15),(30,15)]:
            x,h=corner(v,J,i,y,p)
            turns.append(pic(x,y*.63,320,320,h+[0,0,.047],.457,z=2))
            labels.append(f'{c} {i}  {y} {p}')
    paths.append(traj(c,v,J))
if __name__=='__main__':
    turns=[];labels=[];paths=[]
    for c in sys.argv[1:]:
        inspect(c)
    if turns: sheet(turns,4,labels).save(OUT/'corners.png')
    sheet(paths,1,mode='RGB').save(OUT/'trajectory.png')
    print(Counter(g['mats'][g['mat']].tolist()))
