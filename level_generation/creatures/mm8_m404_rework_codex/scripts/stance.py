"""Measure true bilateral flight, sole heading and root travel using the same fitted skinned feet at each game rate."""
from common import *
from scipy.sparse import csr_matrix
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
rv=ROOT/'review/correction1';sources={'installed':BODY,'previous':ROOT/'work/review1_before/export/mm8_m404.glb','revised':EXPORT}
rates={s:json.loads((ROOT/f'review/after/gait-{s}.json').read_text()) for s in ('standard','maw')}
im=Image.new('RGB',(1160,810),'#f5f7f8');draw=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);report={}
for ver,path in sources.items():
    rig=gg.Glb(path);m=gg.load_meshes(rig)[0];model=Model(Glb(path));soles={};rec={}
    for side in 'LR':
        use=(m.weight([f'B_{side}_Foot',f'B_{side}_Toe*'])>.5)&(m.rest[:,2]<.12)
        i=np.flatnonzero(use)[np.unique(m.vertices[use].round(6),axis=0,return_index=True)[1]]
        joints=m.joints[i];w=m.weights[i];v=np.c_[m.vertices[i],np.ones(len(i))]
        key=joints[:,:,None]*4+np.arange(4);mat=csr_matrix(((w[:,:,None]*v[:,None,:]).ravel(),(np.repeat(np.arange(len(i)),16),key.ravel())),shape=(len(i),4*len(m.bind)))
        z=m.vertices[i,2];lo=m.rest[i,2].min();solid=m.rest[i,2]<lo+.020
        heel=solid&(z<=np.quantile(z[solid],.30));toe=solid&(z>=np.quantile(z[solid],.70));soles[side]=(mat,heel,toe)
    for row,name in enumerate(('Walking','Jog','Sprint')):
        anim=next(a for n,a,_,_ in rig.clips() if n==name);end=max(model.clip_times(name))
        t=np.linspace(0,end,961);W=rig.pose(anim,t);pal=W[:,m.skin_nodes]@m.bind
        trans=pal[:,:,:3,:].transpose(1,3,0,2).reshape(-1,len(t)*3)
        f={};hd={};foot_stats={}
        for side,(mat,heel,toe) in soles.items():
            pos=(mat@trans).reshape(-1,len(t),3).transpose(1,0,2);height=pos[:,:,2].min(1)
            vec=pos[:,toe].mean(1)-pos[:,heel].mean(1);yaw=np.rad2deg(np.arctan2(vec[:,0],-vec[:,1]))
            low=height<height.min()+.003;hd[side]=yaw;f[side]=height
            foot_stats[side]=dict(plant_heading_deg=np.percentile(yaw[low],[0,50,100]),swing_heading_deg=np.percentile(yaw[~low],[0,50,100]),floor_min_mm=height.min()*1000)
        both=np.minimum(f['L'],f['R']);air=both[:-1]>.010;segments=[]
        for i in np.flatnonzero(air&~np.roll(air,1)):
            seq=(i+np.arange(len(air)))%len(air);run=seq[:np.flatnonzero(~air[seq])[0]]
            peak=run[both[run].argmax()];segments.append(dict(start_s=t[i],end_s=t[(run[-1]+1)%len(air)],seconds=end*len(run)/len(air),apex_s=t[peak],height_mm=both[peak]*1000))
        rr={}
        for rule,tiers in rates.items():
            for idx,tier in enumerate(tiers):
                for event in tier['rows']:
                    if event['clip']!=name:continue
                    k=f"{rule}/{idx+4}/{event['state']}";rr[k]=dict(rate=event['rate'],forward_mps=event['speed'],longest_air_s=max((s['seconds'] for s in segments),default=0)/event['rate'])
        pelvis=W[:,rig.names['B_Pelvis'],:3,3]
        rec[name]=dict(feet=foot_stats,max_double_clearance_mm=both.max()*1000,contact_under_10mm_fraction=1-air.mean(),air=segments,rates=rr,pelvis_height_range_mm=np.ptp(pelvis[:,2])*1000,
                       pelvis_horizontal_seam_mm=np.linalg.norm(pelvis[-1,:2]-pelvis[0,:2])*1000)
        if ver=='revised':
            for col in (0,1):
                x0=65+col*565;y0=87+row*255;ww,hh=488,160
                data={s:f[s]*1000 if col==0 else hd[s] for s in 'LR'}
                lo=min(0,min(v.min() for v in data.values()));hi=max(1,max(v.max() for v in data.values()))
                yy=lambda v:y0+hh-(v-lo)/(hi-lo)*hh
                draw.text((x0,y0-42),name+(' · entire foot clearance (mm)' if col==0 else ' · heel-to-toe heading (degrees)'),font=font,fill='#172433')
                for v in np.linspace(lo,hi,4):
                    y=yy(v);draw.line((x0,y,x0+ww,y),fill='#cbd3d9');draw.text((x0-45,y-9),f'{v:.0f}',font=font,fill='#475967')
                for s,c in [('L','#1673a8'),('R','#d1762a')]:
                    xx=x0+t/end*ww;y=yy(data[s]);draw.line(list(zip(xx,y)),fill=c,width=2)
                    if col:
                        loaded=f[s]<f[s].min()+.003
                        for xv,yv in zip(xx[loaded][::4],y[loaded][::4]):draw.ellipse((xv-2,yv-2,xv+2,yv+2),fill=c)
                draw.text((x0,y0+hh+7),'0.00 s',font=font,fill='#475967');draw.text((x0+ww-63,y0+hh+7),f'{end:.2f} s',font=font,fill='#475967')
    report[ver]=dict(source=rig.sha256,clips=rec)
draw.text((65,6),'Blue · left foot     Orange · right foot     Dots · loaded within 3 mm of contact',font=font,fill='#283b48')
im.save(rv/'stance.png');save(rv/'stance.json',report)
