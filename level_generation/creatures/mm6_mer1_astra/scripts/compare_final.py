"""Equal cameras using installed source, finished candidate and the native sprites."""
from boards import *
from PIL import ImageOps
from functools import lru_cache
import csv
source=P.parents[2]/'assets_source/worlds/mm6/models'
old=Glb(source/'mm6_mer1.glb')
oldstick=Glb(source/'mm6_mer1_club.glb')
old.j=old.d
oldstick.j=oldstick.d

@lru_cache(None)
def posed(role):return matrices(role)
@lru_cache(None)
def before(level,role,frame):
    s,m=old.pose(old.frame(role,old.end(role)*frame/(len(posed(role))-1)))
    club=m[next(i for i,n in enumerate(old.d['nodes']) if n.get('name')=='Club')]
    vertices=[];tri=[];tex=[]
    for obj in [old,oldstick]:
        first=obj.skinned_mesh() if obj is old else 0
        levels=[first]+obj.d['meshes'][first].get('extras',{}).get('openyamm_lods',[])
        mesh=obj.d['meshes'][levels[min(level,len(levels)-1)]]
        for prim in mesh['primitives']:
            attrs=prim['attributes']
            x=obj.acc(attrs['POSITION'])
            if obj is old:
                wt=obj.acc(attrs['WEIGHTS_0']).astype(float)
                wt/=wt.sum(1,keepdims=True)
                v=np.einsum('vk,vkab,vb->va',wt,s[obj.acc(attrs['JOINTS_0']),:3],np.c_[x,np.ones(len(x))])
            else:v=(np.c_[x,np.ones(len(x))]@club.T)[:,:3]
            t=obj.acc(prim['indices']).reshape(-1,3).astype(int)
            tri.append(t+sum(map(len,vertices)))
            vertices.append(v@C.T)
            tex.append((obj,prim,obj.acc(attrs['TEXCOORD_0'])[t]))
    return np.vstack(vertices),np.vstack(tri),tex

def oldview(level,role,frame,az,tier,**opts):
    v,f,tex=before(level,role,frame)
    def paint(pt,idx,c,bc):
        out=np.zeros_like(c);offset=0
        for g0,pr,uv in tex:
            k=(idx>=offset)&(idx<offset+len(uv))
            if k.any():
                t=np.einsum('ij,ijk->ik',bc[k],uv[idx[k]-offset])
                out[k]=textured.sample(textured.color(g0,textured.material(pr,tier)),t)
            offset+=len(uv)
        return out
    return rast.view(v,f,az=az,paint=paint,**opts)
@lru_cache(None)
def level_data(l):
    vs,f,c,a=geometry(g,l)
    b,d,_,_=geometry(stick,l)
    return vs,b,np.r_[f,d+len(vs)],a['JOINTS_0'],a['WEIGHTS_0']
def body(l,m):
    v,b,f,j,w=level_data(l)
    skin=np.einsum('vk,vkab,vb->va',w,posemat(m)[j,:3],np.c_[v,np.ones(len(v))])
    return np.r_[skin,b@m[ids.index('Club'),:3,:3].T+joint(m,'Club')]
def levelview(l,role,k,az,tier,**kw):
    return textured.render(body(l,posed(role)[k]),level_data(l)[2],g,stick,az,level=l,tier=tier,**kw)

def comparison():
    items=[]
    for t,pal in enumerate([252,253,770]):
        row=[]
        for i,angle in enumerate([0,-45,-90,-135,180]):
            frame=Image.open(P.parent/f'mm6_mer1/native_variants/mer1sta{i}_{pal}.png').convert('RGBA')
            a=np.array(frame)
            keep=(a[:,:,3]>0)&~((a[:,:,1]>210)&(a[:,:,0]<10)&(a[:,:,2]>210))
            a[~keep,:3]=BG
            sprite=Image.fromarray(a[:,:,:3]).crop(Image.fromarray(keep).getbbox())
            cells=[('MM6',sprite)]
            for label,fun in [('Installed',oldview),('S6',levelview)]:
                im,ids0,_,_=fun(0,'Standing',0,angle,t,res=700,ss=1,at=(0,0,.87),size=1.94,buffers=True)
                cells.append((label,pic(im).crop(Image.fromarray(ids0>=0).getbbox())))
            panel=Image.new('RGB',(888,540),BG)
            for x,(l,im) in enumerate(cells):
                panel.paste(fit(im,(296,540),9,Image.Resampling.NEAREST if x==0 else Image.Resampling.LANCZOS),(296*x,0))
            row.append((f'{pal}    /   {abs(angle)}°    MM6   ·   Installed   ·   S6',panel))
        board(f'family_{pal}','The merchant   /   equal heights',row,2)
        items.extend(row[:1])
    board('family','All three palettes   /   MM6, installed, candidate',items,1)

def closeups():
    m=posed('Standing')[0]
    w=scene(m)
    items=[]
    for t in range(3):
        for d in (1,3):
            for az in (0,-40,-90,180):
                items.append((f'{"ABC"[t]}     {az}°   /   {d} m',pic(draw(w,az,res=412,ss=2,at=(0,-.027,1.548),size=.443*d,persp=d,tier=t))))
    board('tiers','Head at one and three metres    /    common lens',items,4)
    items=[]
    for label,az,center,size in [('Armhole',-42,(-.24,-.05,1.29),.44),('Back',180,(0,.02,1.21),.88),
          ('Pouch',-30,(-.134,-.208,.825),.411),('Cuff and club',-80,(-.329,0,.668),.72),
          ('Boots',-44,(0,0,.218),.63),('Nape',150,(0,.032,1.53),.43)]:
        items.append((label,pic(draw(w,az,res=548,ss=2,at=center,size=size))))
    board('details','Wool and fittings   /   close views',items,3)
    items=[]
    for a in [0,-65,90,180]:
        v,b,f,_,_=level_data(0)
        idx=np.arange(len(F),len(f))
        im=textured.render(B,D,g,stick,a,702,2,selection=idx,size=.594,at=(0,0,.18),wh=.42)
        items.append((f'{a}°',pic(im).transpose(Image.Transpose.FLIP_TOP_BOTTOM)))
    board('club','Club   /   cut waist, worn grip',items,4)
    for angle in [0,-90,180]:
        pic(draw(w,angle,res=1510,ss=1,at=(0,0,.87),size=1.84,wh=.64)).save(A/f'full_{angle}.jpg',quality=96)

def widest(role):
    return int(np.argmax([np.ptp(scene(m)[:,0]) for m in posed(role)]))

def thresholds():
    # Match the projected bounds diameter in ModelLod.h for a 900 px focal length.
    actor=Glb(P/'ready/mm6_mer1.glb')
    with (A/'distances.tsv').open('w') as stream:
        writer=csv.writer(stream,delimiter='\t')
        writer.writerow(['role','key','level','diameter_m','threshold_px','range_m_900px'])
        for role in ['Standing','Dead']:
            lo,hi=actor.bounds(actor.frame(role,0))
            at=(lo+hi)@C.T*.5
            diameter=np.linalg.norm(hi-lo)
            items=[]
            for l,step in enumerate([500,200,80],1):
                step=step if role=='Standing' else step*1.5
                dist=diameter*(.5+900/step)
                writer.writerow([role,0,l,round(diameter,5),step,round(dist,4)])
                assert abs(900*diameter/(dist-diameter*.5)-step)<.001
                for level in range(4):
                    dim=492
                    im=levelview(level,role,0,-12 if role=='Standing' else 45,0,
                                 res=dim,ss=2,at=at,el=0 if role=='Standing' else 30,size=dim*dist/900,persp=dist)
                    title=f'LOD{level}    {step:g} px   /   {dist:.2f} m'
                    if level in (l,l-1):title+='    ·    switch pair'
                    items.append((title,pic(im)))
            board('distances_'+role,role+'   /   engine thresholds   /   all four levels, same camera across each row',items,4)
    for role in ['Attack','Running','Death']:
        k=widest(role)
        items=[]
        for a in [0,-65]:
            for l in range(4):
                im=levelview(l,role,k,a,0,res=504,ss=1,at=(0,-.25,.78),size=2.49)
                items.append((f'{role} {k}   /   {a}°   /   LOD{l}',pic(im)))
        board('widest_'+role,'Maximum width, including club    /    equal scale',items,4)

def distances():
    choices=[('Standing',0,a) for a in [0,-90,180]]+[('Attack',16,-33),('Attack',23,0),('Walk2',8,10),('Jog',5,90),('Death',30,20),('Dead',0,33)]
    for role in ['Attack','Running','Death']:
        sample=(role,widest(role),0)
        if sample not in choices:choices.append(sample)
    with (A/'switch.tsv').open('w') as stream:
        writer=csv.writer(stream,delimiter='\t')
        writer.writerow(['lod','height','role','frame','az','tier','pair','iou','mean_255','p99_255'])
        overview=[]
        for level,h in [(1,550),(2,220),(3,88)]:
            plates=[];large=[]
            for role,k,az in choices:
                for tier in range(3 if role=='Standing' else 1):
                    height=round(h*1.5) if role=='Dead' else h
                    dim=round(height*1.36)
                    at=(0,-.13,.8) if role!='Dead' else (0,-.31,.32)
                    opts=dict(res=dim,ss=2 if level>1 else 1,at=at,el=25 if role=='Dead' else 0,size=2.372,buffers=True)
                    cells=[]
                    for fun in [oldview,levelview]:
                        for l in [level-1,level]:
                            img,idx,_,_=fun(l,role,k,az,tier,**opts)
                            cells.append((img,idx.reshape(dim,opts['ss'],dim,opts['ss']).max((1,3))>=0))
                    for pair,i,j in [('installed switch',0,1),('new switch',2,3),('old to new',1,3)]:
                        x,a=cells[i];y,b=cells[j]
                        err=abs(x-y)[a&b]*255
                        writer.writerow([level,height,role,k,az,'ABC'[tier],pair,round((a&b).sum()/(a|b).sum(),5),
                                         round(err.mean(),2),round(np.percentile(err,99),2)])
                    pair=pic(np.hstack([cells[i][0] for i in [1,3]]))
                    if role=='Standing' and az==0 and tier==0:
                        overview.append((f'LOD{level}   /   {h}px   finer level then new',centre(pic(np.hstack([cells[i][0] for i in [2,3]])),(1496,748))))
                    title=f'{role} {k}   {az}°   {"ABC"[tier]}'
                    if role=='Dead':board(f'corpse{level}',f'Frozen at {height} px  /  installed and new',[(title,pair)],1)
                    else:plates.append((title,pair))
                    if role=='Attack' or (role=='Standing' and (az==0 or tier==0)):
                        bigger=pair.resize((pair.width*3,pair.height*3),Image.Resampling.NEAREST)
                        large.append((title,bigger))
            board(f'lod{level}',f'LOD{level}   /   installed left and new right   /   {h} px',plates,2 if level<3 else 3)
            board(f'zoom{level}',f'LOD{level}  /   3× sample',large,1 if level==1 else 2)
        board('switches','At the switch   /   next finer and current',overview,1)
def centre(im,sz):
    out=Image.new('RGB',sz,BG)
    out.paste(im,((sz[0]-im.width)//2,(sz[1]-im.height)//2))
    return out
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
