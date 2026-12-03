"""Record paired source/candidate trajectories, native events and the posed wing envelope at 64 Hz."""
from pathlib import Path
import csv,json,sys
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parent/'claude_shared/postprocess'),str(P.parents[2]/'tools/mm9_import_discovery')]
from glb_pose import Model,Glb
from convert_abc_model import read_abc,matrix_from_transform,source_animation_pose
import floor_audit,gait_audit,yaml
out=P/'review/motion';donor=read_abc(P/'work/HARPY.abc');model=Model(Glb(P/'export/mm6_hrp.glb'))
old=Model(Glb(P/'work/before_rework/mm6_hrp.glb')); index={n['name']:i for i,n in enumerate(model.glb.json['nodes'])}
jname=[model.glb.json['nodes'][i]['name'] for i in model.joints]
names=['Hips','Spine2','Head','LWing0','LWing1','LWing2','LThigh','LShin','LTarsus','LFoot','LToe0','LToe1','LToe2','LToe3','RThigh','RShin','RTarsus','RFoot','RToe0','RToe1','RToe2','RToe3','Socket_Palm_Left','Socket_Palm_Right']
acts={a.name:a for a in donor.animations}
def raw(name,u):
    a=acts[name];local=source_animation_pose(donor,a,u*a.keyframes[-1].time_ms/1000);world=np.array([matrix_from_transform(t) for t in local])
    for i,n in enumerate(donor.nodes):
        if n.parent_index is not None:world[i]=world[n.parent_index]@world[i]
    return world[:,:3,3]
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def pt(v):return np.round(v,5).tolist()
def phase(clip,u):
    if clip=='Death':
        s=min(np.searchsorted([.36,.60,1.],u,side='right'),2);edges=[0,.36,.60,1]
        return ['DieAir1','Fall1','FallDown1'][s],(u-edges[s])/(edges[s+1]-edges[s])
    if clip=='Attack':return 'HAttackAir1',np.interp(u,[0,1.181/1.75,1],[0,.416/.8,1])
    if clip=='Cast':return 'Rattack1',np.interp(u,[0,1.09/1.625,1],[0,.272/.7,1])
    return {'Standing':'StandAir','Walking':'Fly','Running':'Fly','Hit':'WinceAir1','Fidget':'FidgetAir','Dead':'FallDown1'}[clip],(1 if clip=='Dead' else u)
wings=model.primitives[2];wp=wings['positions'];marks=[]
for sign in [1,-1]:
    # Real feather tips and trailing vs leading marks on the same lateral band.
    edge=(wp[:,0]*sign>np.percentile(wp[:,0]*sign,97))
    band=(wp[:,0]*sign>.76)&(wp[:,0]*sign<.86)
    marks += [edge,band&(wp[:,1]>np.percentile(wp[band,1],78)),band&(wp[:,1]<np.percentile(wp[band,1],22))]
samples={};report={}
for clip in model.clips:
    duration=max(model.clip_times(clip));ts=np.unique(np.r_[np.linspace(0,duration,round(duration*64)+1),[1.181] if clip=='Attack' else [1.09] if clip=='Cast' else []])
    coords=[];skin=[];floor=[]
    for t in ts:
        w=model.world(model.sample(clip,t));pts=[v for v,tri in model.skinned_positions(w)];coords.append(w[[index[n] for n in names],:3,3]);skin.append([pts[2][mask].mean(0) for mask in marks]);floor.append(min(v[:,1].min() for v in pts))
    coords=np.array(coords);skin=np.array(skin);points=dict(zip(names,coords.transpose(1,0,2)))
    info=dict(duration=duration,minY=min(floor),finalMinY=floor[-1],wing_span_x=pt(np.array([(skin[:,0,0]-skin[:,3,0]).min(),(skin[:,0,0]-skin[:,3,0]).max()])),wing_camber_left_deg=pt(np.degrees(np.arctan2(skin[:,2,1]-skin[:,1,1],np.linalg.norm((skin[:,2]-skin[:,1])[:,[0,2]],axis=1)))[[0,-1]]))
    for side,k in [('left',0),('right',3)]:
        chord=skin[:,k+2]-skin[:,k+1]
        camber=np.degrees(np.arctan2(chord[:,1],np.linalg.norm(chord[:,[0,2]],axis=1)))
        info['wing_camber_'+side+'_deg']=pt([camber.min(),camber.max()])
        socket=points['Socket_Palm_'+side.title()]
        info['palm_'+side+'_bounds_xyz_m']=[pt(socket.min(0)),pt(socket.max(0))]
    if clip in ('Attack','Cast'):
        info['event']=1.181 if clip=='Attack' else 1.09
        k=np.argmin(abs(ts-info['event']));info['at_event']={}
        for n in (['LToe1','RToe1'] if clip=='Attack' else ['Socket_Palm_Left','Socket_Palm_Right']):
            rel=points[n]-points['Spine2'];info['at_event'][n]=dict(position=pt(points[n][k]),forward_from_chest=rel[k,2],peak_forward_time=ts[np.argmax(rel[:,2])],peak_height_time=ts[np.argmax(rel[:,1])])
        if clip=='Cast':
            window=np.nonzero(abs(ts-info['event'])<=.045)[0]
            for n in ('Socket_Palm_Left','Socket_Palm_Right'):
                reach=(points[n]-points['Spine2'])[:,2]
                info['at_event'][n]['release_local_peak_s']=float(ts[window[np.argmax(reach[window])]])
        if clip=='Attack':
            for side in ('L','R'):
                a,b,c=(points[side+s] for s in ('Thigh','Shin','Tarsus'))
                knee=np.degrees(np.arccos(np.clip((unit(a-b)*unit(c-b)).sum(1),-1,1)))
                normal=unit(np.cross(points[side+'Toe2']-points[side+'Toe0'],points[side+'Toe1']-points[side+'Toe3']))
                if normal[0,1]>0:normal=-normal
                info['at_event'][side+'Knee']=dict(min_deg=float(knee.min()),max_deg=float(knee.max()),largest_step_deg=float(abs(np.diff(knee)).max()),sole_at_contact=pt(normal[k]))
            lean=points['Spine2'][k]-points['Hips'][k];info['at_event']['chest_minus_hips']=pt(lean)
    if clip in ('Standing','Walking','Running','Fidget'):
        info['loop_max_marker_m']=float(np.max(np.linalg.norm(coords[0]-coords[-1],axis=1)))
    report[clip]=info;samples[clip]=(ts,coords,skin)
with (out/'trajectories.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['clip','time','point','x_m','y_m','z_m'])
    for clip,(ts,co,sk) in samples.items():
        for i,t in enumerate(ts):
            for name,v in zip(names+['left_tip','left_lead','left_trail','right_tip','right_lead','right_trail'],np.concatenate([co[i],sk[i]])):
                wr.writerow([clip,round(t,6),name,*pt(v)])
# Source render uses the actual ABC joints, with phases linked by the impact keys.
roles=['Standing','Walking','Attack','Cast','Hit','Death']
im=Image.new('RGB',(1260,len(roles)*150+50),'#161c24');draw=ImageDraw.Draw(im)
draw.text((12,8),'LoMM HARPY (gold)  /  fitted MM6 (blue)     •     equal action phases, front three-quarter',fill='white')
donor_csv=[]
for row,role in enumerate(roles):
    draw.text((8,48+row*150),role,fill='white')
    ts,co,sk=samples[role]
    for col,u in enumerate([0,.25,.5,(1.181/1.75 if role=='Attack' else 1.09/1.625 if role=='Cast' else .75),1]):
        name,s=phase(role,u);dd=raw(name,s)
        donor_csv.extend([[role,u,name,s,donor.nodes[i].name,*pt(dd[i])] for i in range(len(dd))])
        w=model.world(model.sample(role,ts[-1]*u));mp=w[:,:3,3];x=100+col*228;y=115+row*150
        for pts,par,scale,xmid,color,anchor in [(dd,[n.parent_index for n in donor.nodes],.78,x,'#efc477',1),(mp[:len(mp)-2],model.parent[:len(mp)-2],37,x+112,'#8bd5ff',index['Hips'])]:
            projected=np.c_[pts[:,0]*.80+pts[:,2]*.60,-pts[:,1]+.10*pts[:,2]]
            xy=(projected-projected[anchor])*scale+[xmid,y]
            for i,j in enumerate(par):
                if j is not None and 0<=j<len(xy):draw.line([tuple(xy[i]),tuple(xy[j])],fill=color,width=2)
        draw.text((x-20,y+48),f'{name} {s:.2f}',fill='#b7c8db')
im.save(out/'transfer.jpg',quality=93)
# Inspect both-sided kicks, air reactions and the two death/landing sets directly from ABC keyframes.
takes=['StandAir','Fly','Glide','FidgetAir','HAttackAir1','HAttackAir2','Rattack1','WinceAir1','WinceAir2','DieAir1','Fall1','FallDown1','DieAir2','Fall2','FallDown2','Land']
contact=Image.new('RGB',(1010,95*len(takes)),'#1c2430');draw=ImageDraw.Draw(contact)
for row,name in enumerate(takes):
    a=acts[name];draw.text((5,95*row+44),name,fill='white')
    for col,u in enumerate([0,.2,.4,.6,.8,1]):
        dd=raw(name,u);flat=dd-dd[1]
        xy=np.c_[flat[:,0]*.78+flat[:,2]*.63,-flat[:,1]+.12*flat[:,2]]*.85+[142+col*154,row*95+48]
        for j,node in enumerate(donor.nodes):
            if node.parent_index is not None:draw.line([tuple(xy[node.parent_index]),tuple(xy[j])],fill='#dfbd82',width=2)
contact.save(out/'donor_takes.jpg',quality=92)
historical=Model(Glb(P.parent/'mm6_hrp_claude/export/mm6_hrp.glb'))
hn=[n['name'] for n in historical.glb.json['nodes']]
pose_deviation=[]
for u in np.linspace(0,1,65):
    a=historical.world(historical.sample('Attack',u*max(historical.clip_times('Attack'))))
    b=model.world(model.sample('Attack',u*max(model.clip_times('Attack'))))
    pose_deviation.append(np.linalg.norm(a[[hn.index(x) for x in names],:3,3]-b[[index[x] for x in names],:3,3],axis=1))
report['october_approved_vs_december_same_fraction_joint_distance_m']=dict(p50=float(np.median(pose_deviation)),max=float(np.max(pose_deviation)))
legmarks=[i for i,n in enumerate(names) if any(b in n for b in ('Thigh','Shin','Tarsus','Foot','Toe','Hips','Spine'))]
report['approved_attack_legs_and_spine_max_distance_m']=float(np.max(np.array(pose_deviation)[:,legmarks]))
with (out/'donor_phases.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['role','phase','take','donor_phase','joint','x_LT','y_LT','z_LT']);w.writerows(donor_csv)
def vertices_at(cl,t):return np.concatenate([p for p,tri in model.skinned_positions(model.world(model.sample(cl,t)))])
report['death_to_dead_max_vertex_m']=float(np.linalg.norm(vertices_at('Death',max(model.clip_times('Death')))-vertices_at('Dead',0),axis=1).max())
rows=[dict(r,model=str(P/'export/mm6_hrp.glb')) for r in yaml.safe_load((P/'integration/mm6_actors.yml').read_text())]
report['floor']=floor_audit.audit('mm6',None,2.5,.01,rows);report['gait']=gait_audit.audit('mm6',None,rows)
(out/'flight_combat.json').write_text(json.dumps(report,indent=2))
