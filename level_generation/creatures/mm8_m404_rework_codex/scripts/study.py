"""Measure and draw the actual donor bodies at the matching native phase. No donor mesh is exported."""
from common import *
import convert_abc_model as abc
from PIL import Image,ImageDraw,ImageFont
from hashlib import sha256
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
source=ROOT.parent/'mm8_m404';d=json.loads((source/'animations.json').read_text())['animations']['4']['actions']
ab=abc.read_abc(ROOT/'work/LoMM_LIZARDWARRIOR.abc')
raw=abc.mesh_arrays_for_piece(next(p for p in ab.pieces if p.name=='d_lizard'),0)
iv=np.linalg.inv(np.array(abc.global_bind_matrices(ab)))
raw_names={n.name:n.index for n in ab.nodes}
def lomm(clip,phase):
    a=next(a for a in ab.animations if a.name.lower()==clip.lower())
    pose=abc.source_animation_pose(ab,a,a.keyframes[-1].time_ms*.001*phase)
    w=np.array(abc.global_pose_matrices(pose,[n.parent_index for n in ab.nodes]))
    pal=w@iv;v=raw['positions'];xyz=np.einsum('nk,nkij,nj->ni',raw['weights'],pal[raw['joints']],np.column_stack([v,np.ones(len(v))]))[:,:3]
    return xyz,raw['indices'].reshape(-1,3),w,raw_names
def actor(m,clip,phase):
    name=next(k for k in m.clips if k.lower()==clip.lower());w=m.world(m.sample(name,phase*m.clip_times(name)[-1]))
    meshes=m.skinned_positions(w);v=[];idx=[];off=0
    for vs,ts in meshes:v.append(vs);idx.append(ts+off);off+=len(vs)
    return np.concatenate(v),np.concatenate(idx),w,{n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
sw=Glb(SWORD);pr=sw.json['meshes'][0]['primitives'][0];sv=sw.accessor(pr['attributes']['POSITION']);sf=sw.accessor(pr['indices']).astype(int).reshape(-1,3)
mm8=Model(Glb(BODY))
mm9=Model(Glb(ROOT.parent/'mm9_lizardorc_claude/source/true/lizardorc_true.glb'))
trog=Model(Glb(ROOT.parent/'mm9_troglodyte_claude/source/t1/trog1.glb'))
roles=[('Standing','standing','stand','stand','stand',.0),('Walking','walk','walk','walk','walk',.29),('Attack','attack','WAttack1','Hattack1','hattack1',.718/(38/30)),('Attack2','attack2','Rattack1','Rattack1','Rattack1',.718/(38/30)),('Hit','hit','wince1','wince1','wince1',.26),('Fidget','fidget','fidget2','fidget2','fidget2',.53),('Death','death','die1','die1','die1',.56)]
cells=Image.new('RGB',(1260,len(roles)*177+42),'#242a2c');draw=ImageDraw.Draw(cells)
for j,title in enumerate(['Native MM8 (405)','Installed MM8','LoMM warrior','MM9 Lizard-Orc','MM9 Troglodyte']):draw.text((j*252+8,11),title,font=font,fill='#ecf2f2')
report={}
def draw_body(pos,tri,col,row,scale_height):
    x=pos[:,0];y=pos[:,1];z=pos[:,2];screen=np.column_stack([.85*x-.53*z,-y+.035*(.53*x+.85*z)])
    span=145/scale_height;screen*=span;screen[:,0]+=col*252+125-np.median(screen[:,0]);screen[:,1]+=row*177+200-screen[:,1].max()
    T=pos[tri];norm=unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
    lum=np.clip(.45+.5*abs(norm@unit(np.array([.35,.72,.6]))),.2,1)
    for k in np.argsort((pos[:,0]*.53+pos[:,2]*.85)[tri].mean(1)):
        color=np.array((150,179,174))*lum[k];draw.polygon([tuple(pt) for pt in screen[tri[k]]],fill=tuple(color.astype(int)))
heights=[]
for row,(name,native,lc,oc,tc,u) in enumerate(roles):
    sprite=d[native]['views']['1'];elapsed=np.cumsum([f['duration_ms'] for f in sprite]);f=sprite[min(len(sprite)-1,np.searchsorted(elapsed,u*elapsed[-1]))]
    image=Image.open(source/'native_variants'/(f['native_texture']+'_405.png')).convert('RGBA');image.thumbnail((190,145),Image.Resampling.NEAREST);cells.paste(image,(75,row*177+199-image.height),image)
    draw.text((8,row*177+46),f'{name} {u:.2f}',font=font,fill='white')
    groups=[actor(mm8,name,u),lomm(lc,u),actor(mm9,oc,u),actor(trog,tc,u)]
    verts,faces,pose,nn=groups[0];w=pose[nn['Socket_Sword']];vs=sv@w[:3,:3].T+w[:3,3]
    if not heights:heights=[np.ptp(p[:,1]) for p,*_ in groups]
    item={}
    for col,(pos,tri,w,n) in enumerate(groups,1):
        bone=next((x for x in ('B_L_Hand','Bip01 L Hand','Bip02 L Hand') if x in n));other=bone.replace('_L_','_R_').replace(' L ',' R ')
        lp=w[n[bone],:3,3];rp=w[n[other],:3,3]
        item[['mm8','lomm','orc','trog'][col-1]]=dict(width_height_depth=np.ptp(pos,axis=0)/heights[col-1],both_palms_distance_heights=np.linalg.norm(lp-rp)/heights[col-1],signed_left_minus_right_x=(lp-rp)[0]/heights[col-1])
        pos=pos.copy()
        if col in (2,4):pos[:,0]*=-1
        if col==1:tri=np.concatenate([tri,sf+len(pos)]);pos=np.concatenate([pos,vs])
        draw_body(pos,tri,col,row,heights[col-1])
    report[name]=dict(phase=u,source_clips=[lc,oc,tc],measurements=item)
cells.save(ROOT/'review/donors.jpg',quality=92);save(ROOT/'review/donors.json',report)
