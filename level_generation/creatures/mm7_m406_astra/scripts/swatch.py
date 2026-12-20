"""Orthographic review of the frozen bind in soft studio light. UVs, tangent normals and region ramps."""
from boards import *
from scipy.ndimage import map_coordinates
import sys
sys.path.insert(0,str(P.parent/'claude_shared'))
import tier_textures
tex=P/'textures'
out=R/'s3'
bd=dict(np.load(W/'bound.npz'))
v,t,n=bd['v']*1000,bd['tri'],bd['normals']
uv=np.empty((*t.shape,2),'f')
for part in ['body','head']:
    a=np.load(W/f'{part}_uv.npz')
    uv[a['which']]=a['uv']
basis=np.linalg.inv(uv[:,1:]-uv[:,:1])@(v[t[:,1:]]-v[t[:,:1]])
images={}
def load(part,kind):
    stem='m406_head' if part=='head' else 'm406'
    if (part,kind) not in images:
        if kind=='raw':
            job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part]
            path=P/job['downloads']['texture_urls_0_base_color']['path']
        else:path=tex/f'{stem}_{kind}.png'
        images[part,kind]=np.array(Image.open(path).convert('RGB'))
    return images[part,kind]
def sample(im,u):
    yx=((1-u[:,1])*len(im)-.5,u[:,0]*im.shape[1]-.5)
    return np.stack([map_coordinates(c,yx,order=1,mode='nearest',output='f') for c in im.transpose(2,0,1)],1)
def view(tier,yaw,w,h,center,extent,elev=0,aa=2,only=None,prop=None):
    a,e=np.deg2rad([yaw,elev])
    front=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    U=unit(np.cross([0,0,1],front))
    Z=np.cross(front,U)
    H,B=h*aa,w*aa
    p=np.zeros((*t.shape,4),'f')
    p[:,:,:3]=((v-center)@np.array([U,-Z,-front]).T*[H/extent,H/extent,1]+[B/2,H/2,3000])[t]
    if only is not None:p[~only,:,:3]=0
    z=np.empty((H,B),'f')
    q=np.empty_like(z)
    def plot(f):
        p[:,:,3]=f
        z.fill(1e5)
        draw(B,H,q.ctypes.data,z.ctypes.data,len(t),p.ctypes.data)
        return q[z<1e5]
    ids=plot(np.arange(len(t))[:,None]).round().astype(int)
    st=np.stack([plot(u) for u in uv.transpose(2,0,1)],1)
    normals=unit(np.stack([plot(d) for d in n.transpose(2,0,1)],1))
    pic=np.zeros_like(normals)
    if prop is not None:
        m=bd['head'][ids]==2
        if m.any():
            lum=.52+.65*np.maximum(0,normals[m]@unit(.86*front-.46*U+.71*Z))
            pic[m]=sample(prop,st[m])*lum[:,None]
    for i,part in enumerate(['body','head']):
        m=bd['head'][ids]==i
        if not m.any():continue
        u=st[m]
        base=sample(load(part,'raw' if tier=='raw' else 'basecolor'),u)
        spec=0
        N=normals[m]
        if tier!='raw':
            mask=sample(load(part,'region_mask'),u)/255
            if tier=='mask':
                pic[m]=base*.23+mask[:,0,None]*[32,180,160]
                continue
            ramps=json.loads((tex/'m406_ramps.json').read_text())['materials'][i]['ramps']['m406_'+tier]
            base=tier_textures.apply(base/255,mask,ramps)*255
            vx,vy=basis[ids[m]].transpose(1,0,2)
            X=unit(vx-N*np.sum(vx*N,1,keepdims=True))
            Y=np.cross(N,X)
            Y*=np.sign(np.sum(Y*vy,1,keepdims=True))
            x,y,g=(sample(load(part,'normal'),u)/127.5-1).T
            N=unit(X*x[:,None]+Y*y[:,None]+N*g[:,None])
            s,r,metal=(sample(load(part,'orm'),u)/255).T
            spec=s*(.38+.62*metal)*np.maximum(0,N@unit(.87*front-.25*U+.4*Z))**(8+72*(1-r))
        key=np.maximum(0,N@unit(.86*front-.46*U+.71*Z))
        bounce=np.maximum(0,N@unit(-.52*front+.79*U+.42*Z))
        fill=np.maximum(0,N@unit(front+.63*U))
        lum=.38+.52*key+.35*bounce**2+.20*fill
        pic[m]=base*lum[:,None]+np.reshape(spec,(-1,1))*99
    canvas=np.broadcast_to(np.linspace((53,60,71),(92,99,108),H,dtype='f')[:,None],(H,B,3)).copy()
    canvas[z<1e5]=pic
    if tier!='mask':
        for step in (3,10,26):
            for d in (-step,step):
                for axis in (0,1):
                    gap=z-np.roll(z,d,axis)
                    canvas*=1-(.032*((gap>step*extent/H)&(gap<170)))[:,:,None]
    return Image.fromarray(canvas.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
def bust(tier,a=0):
    return view(tier,a,424,492,(0,-15,1531),417)
def body(tier,a=0):
    return view(tier,a,460,678,(-42,0,879),1840)
def titled(img,title):
    page=Image.new('RGB',(img.width,img.height+27))
    page.paste(img,(0,27))
    return caption(page,title)

def proof():
    sheet([titled(body(k,a),f'M406 {k.upper()}    /    {name}    /    {pal}') for a in [0,180]
        for k,name,pal in zip('abc',['Swordsman','Guard','Adventurer'],[70,74,409])],3).save(out/'tiers.png')
    sheet([titled(bust(k,a),label) for k,label in [('raw','Meshy'),('b','Corrected')] for a in [0,-54,166]],3).save(out/'portrait.png')
    sheet([titled(body(k,a),label) for k,label in [('raw','Meshy'),('b','Corrected')] for a in [0,180]],2).save(out/'repair.png')
    thumbs=[background(reference(6)[0]).crop((194,272,1060,1095)).resize((80,76)),Image.open(R/'seventy.png').crop((240,38,320,114))]
    thumbs+=[view(k,a,80,76,(0,-15,1507),261,aa=6) for k,a in [('raw',0),('b',0),('b',-35)]]
    row=sheet(thumbs,5)
    result=Image.new('RGB',(1200,346),(49,54,63))
    result.paste(row,(400,34))
    result.paste(row.resize((1200,228),Image.Resampling.NEAREST),(0,118))
    caption(result,'06    /    Peasant    /    Meshy    /    Guard front and turn       •       70 px, 3× below').save(out/'small.png')
    sheet([titled(view('b',a,482,486,c,span,elev),title) for a,c,span,elev,title in [
        (0,(0,0,1192),437,0,'Linen and belt'),(180,(0,0,1192),437,0,'Back'),
        (-73,(-151,0,1164),442,-6,'Armhole and shirt'),(-72,(-220,0,1490),502,0,'Coif and arm'),
        (-22,(-158,-20,528),442,0,'Knee and greave'),(10,(-132,-49,165),420,0,'Sabatons')]],3).save(out/'detail.png')
    sheet([titled(view('b',a,450,460,v[s['hands'][j]].mean(0)+(0,0,31),318,e),title) for a,j,e,title in
           [(48,0,28,'Left'),(-48,1,28,'Right'),(-150,0,-12,'Left palm'),(150,1,-12,'Right palm')]],2).save(out/'hands.png')
    cloth=(bd['tag']=='Lining')|((bd['tag']=='Binding')&(v[t,2].max(1)<1000))
    sheet([titled(view(k,a,402,452,(0,0,1020 if only is None else 840),807 if only is None else 560,only=only),title) for k in ['mask','c']
           for a,title,only in [(0,'Front',None),(180,'Back',None),(0,'Rear lining',cloth&(v[t,1].mean(1)>0)),
                              (180,'Front lining',cloth&(v[t,1].mean(1)<0))]],4).save(out/'lining.png')

if __name__=='__main__':proof()
