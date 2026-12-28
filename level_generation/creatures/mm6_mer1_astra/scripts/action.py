from boards import *
from PIL import ImageOps
def master():
    pairs=[]
    for f,az in [('01_front',0),('00_three_quarter',-45),('03_left',-90),('02_back',180),('04_right',90)]:
        src=P.parent/'mm6_mer1_rebuild_claude/references_hd'/f'{f}.png'
        im=Image.open(src).convert('RGBA')
        m=matrices('Standing')[0]
        w=scene(m)
        if im.getextrema()[3][0]==0:im=im.crop(im.getbbox())
        canvas=Image.new('RGB',(354,593),BG)
        im=ImageOps.contain(im,canvas.size)
        canvas.paste(im,((354-im.width)//2,(593-im.height)//2),im)
        pairs.append((f,canvas))
        arr=rast.view(w*.001,allfaces,[.79,.74,.66],az=az,size=1.92,res=593,ss=2)
        pairs.append(('GLB   '+str(az)+'°',pic(arr).crop((120,0,474,593))))
    board('clay','Body masters    /    GLB clay    /    details restored from the native sprites',pairs,10)
def trajectory(M):
    rows=[]
    for az in (0,-90):
        w=scene(M[23])
        img=pic(draw(w,az,res=946,ss=1,at=(0,-.17,.92),size=2.39))
        im=Image.blend(img,Image.new('RGB',img.size,(19,23,29)),.46)
        pen=ImageDraw.Draw(im)
        for k,rgb,path in [('R wrist','#66dbe6',joint(M,'R_Hand')),('L wrist','#d498f2',joint(M,'L_Hand')),
                         ('Club tip','#ffbd5b',joint(M,'Club')+M[:,ids.index('Club'),:3,2]*443)]:
            pts=[(473+(x if az==0 else -.17*1000-y)*.396,473-(z-920)*.396) for x,y,z in path]
            pen.line(pts,fill=rgb,width=2)
            for i,(x,y) in enumerate(pts):
                d=5 if i==23 else 2.8
                pen.ellipse((x-d,y-d,x+d,y+d),fill=rgb)
                if i==23:pen.ellipse((x-10,y-10,x+10,y+10),outline='white',width=2)
                if k=='Club tip' and i in (0,10,16,19,21,23,25,29,39,48):
                    pen.text((x+4,y-22),str(i),font=font(18),fill=rgb)
            pen.text(({'R wrist':23,'L wrist':146,'Club tip':258}[k],13),k,fill=rgb,font=font(20))
        rows.append(('Front' if az==0 else 'Right side',im))
    board('trajectory','30 Hz    /    circles mark impact at key 23    /    tip at shaft axis +443 mm',rows,2)
def strike():
    M=matrices('Attack')
    trajectory(M)
    views=[];samples=[];track=[]
    idx=[0,5,8,12,16,19,20,21,22,23,24,25,26,28,32,39,45,51,55,61]
    for i,m in enumerate(M):
        w=scene(m)
        image=pic(draw(w,0,res=450,ss=1,at=(0,0,1.52),size=2.53,persp=2.65))
        views.append(image)
        if i not in idx:continue
        samples.append((f'{i:02}   {i/30:.3f} s'+('   IMPACT' if i==23 else ''),image))
    board('victim','Eye height 1.52 m    /    distance 2.65 m    /    attack',samples,5)
    times=np.r_[np.linspace(0,750,24),750+np.arange(1,len(M)-22)*1000/30]
    views[0].save(A/'victim.webp',save_all=True,append_images=views[1:],duration=np.diff(np.rint(times).astype(int)).tolist(),loop=0,quality=88)
    for az in [-40,45,90,-90]:
        for i in [13,17,20,21,22,23,25,29]:
            w=scene(M[i])
            track.append((f'{az}°   key {i}',pic(draw(w,az,res=330,at=(0,-.18,.90),size=2.43))))
    board('cross','Wind-up, blow and follow-through    /    both sides and both diagonals',track,8)
def wrists(role):
    M=matrices(role)
    frames=np.unique(np.rint(np.linspace(0,len(M)-1,8)).astype(int))
    if role=='Attack':frames=[0,3,5,7,14,18,21,22,23,24,25,32,41,53,56,60]
    items=[]
    for side in ['R_','L_']:
        keep=np.r_[[lab0.startswith(side) and 'Boot' not in lab0 for lab0 in lab],np.full(len(B),side=='R_')]
        sel=allfaces[keep[allfaces].all(1)]
        for az in [-68,68]:
            for i in frames:
                m=M[i];w=scene(m)
                local=(w-joint(m,side+'Hand'))@m[ids.index('B_'+side+'Hand'),:3,:3]
                im=textured.render(local,sel,g,stick,az,320,1,selection=np.flatnonzero(keep[allfaces].all(1)),
                                   el=-25,at=(0,0,-.055),size=.290)
                items.append((f'{side[0]}  {i:02}',pic(im)))
    board('wrists_'+role,role+'    /    isolated arms in wrist coordinates    /    two sides',items,8)
def inspection(role):
    # Every exported key, one view down each sleeve. Also retain the two-angle full size boards.
    M=matrices(role)
    keep=[]
    for b in ('R_','L_'):
        use=np.array([k.startswith(b) and 'Boot' not in k for k in lab])
        keep.append(F[use[F].all(1)])
    page=[]
    for i,m in enumerate(M):
        w=scene(m)[:len(v)]
        for b,f in zip(('R_','L_'),keep):
            local=(w-joint(m,b+'Hand'))@m[ids.index('B_'+b+'Hand'),:3,:3]
            select=np.flatnonzero(np.array([k.startswith(b) and 'Boot' not in k for k in lab])[F].all(1))
            im=textured.render(local,f,g,stick,66 if b=='R_' else -66,114,1,selection=select,el=-32,at=(0,0,-.024),size=.20)
            page.append(im)
    rast.sheet(page,16,P/f'work/tmp/all_{role}.jpg')
if __name__=='__main__':
    strike()
    for role in roles:
        if role in ['Attack','Hit','Fidget','Death']:wrists(role)
        inspection(role)
