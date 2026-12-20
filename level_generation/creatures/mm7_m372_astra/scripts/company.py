"""One scale for the group, one physical distance per row for the portrait study."""
from review import *
import sys
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
from collections import Counter
def actor(name):
    world='mm7' if name=='m352' else 'mm6'
    stem=f'{world}_{name}_astra'
    path=P.parent/stem/'export'/(stem+'.glb')
    if name=='installed':path=work/'before_install/mm7_m372.glb'
    g=Glb(path)
    m=Model(g)
    pose=m.world(m.sample('Standing',0))
    palette=pose[m.joints]@m.inverse_binds
    vs=[];ts=[];ns=[]
    count=Counter()
    for p,(v,t) in zip(m.primitives,m.skinned_positions(pose)):
        node=p['node']
        src=g.json['meshes'][g.json['nodes'][node]['mesh']]['primitives'][count[node]]
        count[node]+=1
        n=g.accessor(src['attributes']['NORMAL'])
        assert n.shape==v.shape
        if p['skinned']:
            n=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],n)
        else:n=n@pose[node,:3,:3].T
        ns.append(unit(n[:,[0,2,1]]*[1,-1,1])[t])
        ts.append(t+sum(map(len,vs)))
        vs.append(v[:,[0,2,1]]*[1000,-1000,1000])
    return np.vstack(vs),np.vstack(ts),np.vstack(ns)

def trial(name):
    v=np.load(work/(name+'.npy'))
    n=normals(v,T)
    h=sections['head']
    u,_,vt=np.linalg.svd((V[:h]-V[:h].mean(0)).T@(v[:h]-v[:h].mean(0)))
    fixed=(T.max(1)<h)|(np.isin(tags,['Bead','Gold'])&(V[T[:,0],2]>1440))
    n[fixed]=N[fixed]@(u@vt)
    if name=='hang':n[~np.isin(tags,['Sleeve','Arm','Hand','Nail','Lining','Stocking','Shoe','Sole'])]=N[~np.isin(tags,['Sleeve','Arm','Hand','Nail','Lining','Stocking','Shoe','Sole'])]
    return v,T,n

scales={'pfem':106.6034,'dru1':110.4,'m372':102.9,'m352':105.74,'gua':107.27,'installed':102.9}
def group(standing=None):
    actors={k:actor(k) if k!='m372' else standing or trial('hang') for k in scales}
    pictures=[];labels=[];heights={}
    for k,(v,t,n) in actors.items():
        p=v*scales[k]/1000
        heights[k]=dict(scale=scales[k],crown=p[:,2].max(),bottom=p[:,2].min())
        print(k,heights[k])
        pictures.append(draw(p,t,n,np.full(len(t),.4),camera(0),[0,0,104],316,672,2.95)[0])
        labels.append(f'{k}    {p[:,2].max():.2f} units   ×{scales[k]:.2f}')
    sheet('s2/lineup' if standing else 'lineup',pictures,6,labels)
    if standing:return
    (work/'heights.json').write_text(json.dumps(heights,indent=2))
    pictures=[];labels=[]
    for d in [1000,1500]:
        for angle in [-25,0,25]:
            for k in ['pfem','m372','dru1']:
                v,t,n=actors[k]
                top=v[v[:,2]>v[:,2].max()-200]
                center=[np.median(top[:,0]),np.median(top[:,1]),v[:,2].max()-125]
                if k=='m372':center=[0,0,V[marks['eye'],2]]
                pictures.append(draw(v,t,n,np.full(len(t),.415),camera(angle),center,410,402,1220/d,d)[0])
                labels.append(f'{k}      {d/1000:.1f} m      {angle}°')
    sheet('close',pictures,3,labels)
    frames=[];labels=[]
    v,t,n=actors['m372']
    for i,a in [(0,0),(2,-90)]:
        im=Image.open(P.parent/f'mm7_m372/native/m372sa{i}.png').convert('RGBA')
        im=im.crop(im.getchannel('A').getbbox())
        im=im.resize((round(654*im.width/im.height),654),Image.Resampling.NEAREST)
        canvas=Image.new('RGB',(374,700),(54,59,65))
        canvas.paste(im,((374-im.width)//2,23),im.getchannel('A'))
        frames.extend((canvas,draw(v,t,n,tone,camera(a),[0,0,849],374,700,654/1698)[0]))
        labels.extend((f'm372sa{i}',f'{a}°   /   hang'))
    sheet('standing',frames,4,labels)

def compare_form():
    # Match the 07 camera, placing the pupil midpoint on the same pixel for both neutral heads.
    angle,scale,x,y=cameras[7]
    axes=camera(angle)
    eye=V[[marks['eye'],marks['eye_R']]].mean(0)
    aim=([0,0,1698.41]+axes[0]*(627-x)/scale+axes[1]*(y-627)/scale)
    donor=np.load(P.parent/'mm6_pfem_astra/work/bound.npz')
    other=donor['v']*1000
    pupil=other[[385,1414]].mean(0)
    images=[ImageOps.grayscale(reference(7)[0]).convert('RGB')]
    for v,t,n,c in [(other,donor['tri'],donor['normals'],aim+pupil-eye),(V,T,N,aim)]:
        images.append(draw(v,t,n,None,axes,c,1254,1254,scale,key_only=True)[0])
    sheet('face_three',[im.crop((245,0,1095,865)) for im in images],3,
          ['07    /    master','pfem    /    upper left key','M372    /    upper left key'])
    views=[draw(V,T,N,tone,camera(a,e),[0,0,345 if e==0 else 215],780,820,.94)[0]
           for a,e in [(0,0),(90,0),(28,-30)]]
    sheet('hem',views,3,['Front','Left','Below   /   30°'])

def details():
    pictures=[];labels=[]
    for s,hand in [(1,'Left'),(-1,'Right')]:
        u,f,h=np.array(sections['axes'])*[s,1,1]
        keep=np.isin(tags,['Nail','Hand','Arm'])&(V[T[:,0],0]*s>0)
        center=V[T[tags=='Hand']].reshape(-1,3)
        center=center[center[:,0]*s>0].mean(0)
        dorsal=N[(tags=='Nail')&(V[T[:,0],0]*s>0)].mean((0,1))
        if dorsal@f<0:f=-f
        for label,front in [('back',f),('palm',-f),('edge',-u)]:
            axes=np.array([np.cross(-h,front),-h,front])
            pictures.append(draw(V,T[keep],N[keep],tone[keep],axes,center,372,500,2.27)[0])
            labels.append(f'{hand}    {label}')
    sheet('hands',pictures,3,labels)
    pictures=[];labels=[]
    for label,a,e,c,span,parts in [
        ('Shoe',53,12,[138,-70,67],315,['Stocking','Shoe','Sole']),
        ('Sole',88,-42,[138,-70,62],329,['Stocking','Shoe','Sole']),
        ('Ring and cord',-47,5,[-114,-98,1046],285,[]),
        ('Hem',23,-13,[0,0,72],840,[]),
        ('Sleeve mouth',26,-12,[309,-16,825],656,[]),
        ('Below the cuff',31,-46,[318,-2,873],598,[]),
        ('Hairline',21,31,[0,-33,1590],306,[]),
        ('Cowl',155,7,[0,0,1453],550,[]),
        ('Neckline',-20,2,[0,-38,1360],436,[])]:
        keep=np.isin(tags,parts)&(V[T[:,0],0]>0) if parts else np.ones(len(T),bool)
        pictures.append(draw(V,T[keep],N[keep],tone[keep],camera(a,e),c,510,510,510/span)[0])
        labels.append(label)
    sheet('details',pictures,3,labels)

def trials():
    for name,names,angles,w,h,c,span in [
        ('arms',['hang','forward','wide','overhead','hips','elbow'],[0,52,93,158],480,440,[0,0,1203],1590),
        ('shoulders',['hang','forward','wide','overhead','hips','elbow'],[0,55,115,180],380,323,[171,0,1345],476),
        ('legs',['stride','knee'],[0,60,90,160],450,524,[0,0,628],1350),
        ('look_left',[f'look{y}_{a}' for y in (60,0) for a in (-35,0,35) if y or a],
            [0,60,113,180],381,359,[0,0,1500],563),
        ('look_right',[f'look-60_{a}' for a in (-35,0,35)], [0,-60,-113,180],381,359,[0,0,1500],563)]:
        pictures=[];labels=[]
        for pose in names:
            v,t,n=trial(pose)
            for cloth in ([True,False] if name=='legs' else [True]):
                keep=np.ones(len(T),bool) if cloth else np.isin(tags,['Stocking','Shoe','Sole'])
                for a in angles:
                    center=c if name!='shoulders' else [171,-51 if pose=='forward' else 0,1345]
                    pictures.append(draw(v,t[keep],n[keep],tone[keep],camera(a),center,w,h,w/span)[0])
                    labels.append(f'{pose}     {a}°'+('' if cloth else '      inside'))
        sheet(name,pictures,len(angles),labels)
if __name__=='__main__':
    compare_form()
    details()
    if '--studies' in sys.argv:
        group()
        trials()
