"""Orthographic review of the reimported mesh at 60 Hz, shared albedo and lighting across both takes."""
from bind import P,work,start,size,roles,sides,keys,V,T,unit,sys,np
from clay import tri,corners,clay,Image,ImageDraw,ImageFont
import subprocess
from scipy.ndimage import gaussian_filter1d
sys.path[:0]=[str(P.parent / f) for f in ('claude_shared','mm7_m274_texpass_claude/scripts')]
from region_variants import read_glb
from viewer_variants import image
out=P/'review/s5'
temp=work/'s5'
viewer=P/'review/viewer'
bg='#182330'
font=ImageFont.truetype('DejaVuSans.ttf',16)
strong=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
teal='#75ebc8'
gold='#ffbc6c'

# Three maps in a 2048 x 3072 sheet so the clay depth pass can also interpolate UVs.
atlas=np.zeros((3072,2048,3),np.uint8)
coords=np.full((*tri.shape,2),np.nan)
for i,(part,x,y) in enumerate([('body',0,0),('head',0,2048),('staff',1024,2048)]):
    doc,buf=read_glb(work/'staff_lod0.glb' if i==2 else viewer/'cle_b_lod0.glb')
    pr=doc['meshes'][0]['primitives'][i%2]
    base=doc['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    tex=image(doc,buf,base).convert('RGB')
    atlas[y:y+tex.height,x:x+tex.width]=tex
    uv=np.load(work/(part+'_uv.npz'))
    ix=uv['which'] if i!=2 else slice(len(T),None)
    coords[ix]=uv['uv']*[tex.width,-tex.height]+[x,y+tex.height]
assert np.isfinite(coords).all()
def camera(direction):
    d=unit(np.array(direction))
    u=unit(np.cross([0,1,0] if d[2]==1 else [0,0,1],d))
    return np.stack((u,np.cross(d,u),d),1)

def subject(side):
    if side=='Body':return slice(None),slice(None)
    lo=start+size*sides.index(side)
    mask=(tri.min(1)>=lo)&(tri.max(1)<lo+size)
    if side=='Left':mask|=tri.min(1)>=len(V)
    return slice(lo,lo+size),np.flatnonzero(mask)

def frame(p,mask,center,span,w,h,ss=2):
    # p is in right, up, depth coordinates, in metres.
    t,c=tri[mask],corners[mask]
    a,b,d=p[t].transpose(1,0,2)
    face=unit(np.cross(b-a,d-a))
    n=np.zeros((corners.max()+1,3))
    for k in range(3):np.add.at(n,c[:,k],face)
    n=unit(n)[c]
    sun=np.maximum(0,n@unit([-.47,.64,.76]))
    rim=np.maximum(0,n@unit([.78,.53,-.42]))
    light=.53+.57*sun+.34*rim**2+.09*np.maximum(0,n[:,:,2])
    s=h*ss/span
    proj=p[t]*[s,-s,-1]+[w*ss/2-center[0]*s,h*ss/2+center[1]*s,4]
    z=np.empty((h*ss,w*ss),'f')
    def paint(attr):
        buf=np.ascontiguousarray(np.dstack((proj,attr)),'f')
        data=np.zeros_like(z)
        z.fill(20)
        clay(w*ss,h*ss,data.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
        return data
    u,v=(paint(coords[mask,:,i]) for i in range(2))
    lum=paint(light)
    visible=z<19
    rgb=np.empty((*z.shape,3),np.uint8)
    rgb[:]=[46,54,65]
    pixels=atlas[v[visible].astype(int),u[visible].astype(int)]
    rgb[visible]=np.minimum(255,pixels*lum[visible,None])
    assert len(pixels)>150
    im=Image.fromarray(rgb)
    return im.resize((w,h),Image.Resampling.LANCZOS) if ss>1 else im

def poses(role,after):
    a=np.load((temp if after else work)/(role+'_combined.npy'))
    a[:,:len(V)]=np.load(temp/(role+'_actual.npy') if after else work/('s4_'+role+'.npy'))
    assert len(a)==roles[role]+1
    return a*.001

def fit(p):
    lo,hi=p[...,:2].min(-2),p[...,:2].max(-2)
    return (lo+hi)/2,hi-lo

def times(role):
    if role in ('Cast','Attack'):
        return [0,6,10,14,18,24,33 if role=='Cast' else 32,40,47,52,58,68]
    if role=='Death':return [0,22,44,58,78,105]
    if role=='Hit':return [0,7,12,20,31,45]
    if role=='Dead':return np.linspace(0,2,6)
    return np.rint(np.linspace(0,roles[role]*(5/6 if role in ['Walking','Jog','Standing'] else 1),6)).astype(int)

def sheet(role,side,view,eye,takes):
    group,mask=subject(side)
    count=times(role)
    w,h=(288,334) if side=='Body' else (300,268)
    stride=h*2+38
    im=Image.new('RGB',(84+6*w,50+stride*(len(count)//6)),bg)
    draw=ImageDraw.Draw(im)
    draw.text((14,11),f'{role}    /    {side}    /    {view}',font=strong)
    draw.text((im.width-18,13),'MM6    ·    Cleric B    /    60 Hz    /    seconds',anchor='ra',font=font,fill='#a8bfd0')
    for i,j in enumerate(count):
        x=84+(i%6)*w
        y=46+(i//6)*stride
        draw.text((x+w/2,y),f'{j/60:.4f}',font=font,anchor='ma',fill=gold if j in [32,33] and role in ['Cast','Attack'] else 'white')
        pair=takes[:,round(j)]@camera(eye)
        centers,dims=fit(pair[:,group])
        span=1.11*np.max(dims*[h/w,1])
        for k,(label,color) in enumerate([('Before',gold),('After',teal)]):
            top=y+25+k*h
            if i%6==0:draw.text((10,top+h/2),label,font=font,fill=color,anchor='lm')
            im.paste(frame(pair[k],mask,centers[k],span,w-3,h-3),(x,top))
    im.save(out/role/(side+'-'+view+'.png'))

def sheets(role):
    (out/role).mkdir(exist_ok=True)
    takes=np.stack([poses(role,False),poses(role,True)])
    if role=='Dead':assert np.abs(takes-takes[:,:1]).max()<1e-5
    for side in ['Right','Left','Body']:
        sign=-1 if side=='Right' else 1
        eyes={'front':[0,-1,0],'outer':[sign,0,0],'inner':[-sign,0,0],
              'top':[0,0,1],'three-quarter':[sign*.82,-1,.37]}
        if side=='Body':eyes={'front':[0,-1,.12],'side':[-1,0,.18]}
        if side!='Body' and role in ['Standing','Fidget']:continue
        for view,eye in eyes.items():sheet(role,side,view,eye,takes)
    if role=='Cast':source()
    print(role,'strips',flush=True)

def source():
    from poses import aim,track,spell,reach,release
    x=np.load(temp/'actions.npz')['CastX']
    im=Image.new('RGB',(1692,672),bg)
    draw=ImageDraw.Draw(im)
    draw.text((18,10),'Cast    /    right side    /    elbow flexion in 3D',font=strong)
    draw.text((660,12),'Mirrored Mixamo · Spell Cast',font=font,fill=gold)
    draw.text((976,12),'Cleric · Stage 5',font=font,fill=teal)
    draw.text((1238,12),'Shoulder aligned, segment lengths matched',font=font)
    for k,j in enumerate(times('Cast')):
        # Same retiming as the source body clip. Mirroring X leaves the side projection unchanged.
        f=np.interp(j,[0,32,68],[0,release,len(reach)-1])
        joints=['Arm','ForeArm','Hand']
        ref=np.array([aim@track(spell['Left'+n],f) for n in joints])
        actual=x[j,[keys.index('Right'+n) for n in joints]]
        lengths=np.linalg.norm(np.diff(actual,axis=0),axis=-1)
        ox,oy=k%6*282,50+k//6*310
        draw.rectangle((ox+3,oy,ox+279,oy+303),fill='#2a3644')
        draw.text((ox+14,oy+9),f'{j/60:.4f} s',font=font)
        for i,(pose,color) in enumerate([(ref,gold),(actual,teal)]):
            dirs=unit(np.diff(pose,axis=0))
            angle=np.rad2deg(np.arccos(np.clip(dirs[0]@dirs[1],-1,1)))
            xy=np.vstack(([0,0],np.cumsum(dirs[:,1:]*lengths[:,None],axis=0)))
            xy=[tuple(p) for p in (xy*[-475,-475]+[ox+61,oy+99])]
            draw.line(xy,fill=color,width=7-3*i)
            for a,b in xy:
                r=7-3*i
                draw.ellipse((a-r,b-r,a+r,b+r),fill=color)
            draw.text((ox+124+80*i,oy+9),f'{angle:.1f}°',font=font,fill=color)
    im.save(out/'Cast/source.png')

def movie():
    film=temp/'film'
    film.mkdir(exist_ok=True)
    i=0
    settle=[]
    w,h=352,352
    for role in ['Cast','Attack','Jog','Walking','Hit','Fidget','Standing','Death','Dead']:
        a=poses(role,True)
        screens=[Image.new('RGB',(3*w,h+48),bg) for _ in a]
        main=[1,-.6,.18] if role in ['Attack','Death','Dead'] else [-.43,-1,.19]
        for col,(side,view) in enumerate([('Right',[-1,-.28,.13]),('Body',main),('Left',[1,-.5,.15])]):
            p=a@camera(view)
            group,mask=subject(side)
            centers,dims=fit(p[:,group])
            if side=='Body':
                mid,full=fit(p.reshape(-1,3))
                centers[:]=mid
                span=1.09*full.max()
            else:
                smooth=gaussian_filter1d(centers,2,axis=0)
                span=1.09*np.max(dims+2*abs(smooth-centers))
                centers=smooth
            if role=='Death':settle.append((centers[-1],span))
            if role=='Dead':centers[:],span=settle[col]
            for j,im in enumerate(screens):
                im.paste(frame(p[j],mask,centers[j],span,w-2,h-2,ss=1),(w*col,43))
                title=f'{role}    ·    {j/60:.3f} s' if col==1 else side+' arm'
                ImageDraw.Draw(im).text((col*w+w/2,11),title,font=strong,anchor='ma',fill='white' if col==1 else teal)
        for im in screens:
            im.save(film/f'{i:04d}.png',compress_level=1)
            i+=1
        print(role,i,flush=True)
    assert i==sum(n+1 for n in roles.values())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','60','-i',str(film/'%04d.png'),
        '-frames:v',str(i),'-vcodec','libx264','-threads','4','-pix_fmt','yuv420p','-crf','15',
        '-movflags','+faststart',str(out/'arms.mp4')],check=True,timeout=140)

if __name__=='__main__':
    for role in sys.argv[1:] or [*roles,'movie']:
        if role=='movie':movie()
        else:sheets(role)
