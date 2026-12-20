"""Supplementary clay sheets. Orthographic except for the metre closeups."""
from grip import *

def sheet(name,cols,views):
    for i,(label,img) in enumerate(views):
        w,h=img.size
        if not i:
            rows=(len(views)+cols-1)//cols
            board=Image.new("RGB",(w*cols,(h+37)*rows),'#171f28')
            dr=ImageDraw.Draw(board)
        x,y=(i%cols)*w,(i//cols)*(h+37)
        board.paste(img,(x,y))
        dr.text((x+15,y+h+6),label,fill='#d3d9dc',font=ImageFont.truetype('DejaVuSans.ttf',17))
    board.save(out/(name+'.png'))

def tile(b,at,scale,w,h,v=V,t=T,n=N,grey=tone,d=0):
    uv=project(v,b,at,d)*[scale,scale,1]+[w/2,h/2,0]
    return render(uv,b,w,h,t,n,grey)[0]

def close():
    sheet('portraits',3,[(f'1 m    /    {el}° elevation    /    {az:+}°',
             tile(basis(az,el),[0,-30,1620],1.81,514,556,d=1000)) for el in (0,35) for az in (0,-39,65)])
    # At the same angular height, retain an unscaled 70 px portrait beneath each face.
    head=master(6)
    ref=Image.new("RGB",head.size,'#2b333d')
    ref.paste(head,mask=head.getchannel('A'))
    frames=[]
    for name,pic in [('06   /   master',ref.crop((112,0,1140,1112)).resize((514,556),Image.Resampling.LANCZOS)),
                     ('First pass   /   1 m',Image.open(W/'original_s1/review/portraits.png')),
                     ('Revision   /   1 m',Image.open(out/'portraits.png'))]:
        view=pic.crop((0,0,514,556))
        card=Image.new('RGB',(514,662),'#2b333d')
        card.paste(view)
        card.paste(view.resize((91,98),Image.Resampling.LANCZOS),(211,560))
        frames.append((name+'    /    70 px',card))
    sheet('face_revision',3,frames)
    sheet('details',3,[(label,tile(basis(a,e),at,s,470,610)) for label,a,e,at,s in (
        ('Vest   /   front',-10,6,[0,-67,1248],1.18),
        ('Vest   /   back',168,0,[0,80,1248],1.18),
        ('Cords   /   side',97,6,[138,0,660],.658),
        ('Wrap and wrist',55,0,[308,-15,1053],1.88),
        ('Cuffs and heels',-142,5,[0,0,115],.858),
        ('Toe and sole',50,9,[205,-27,118],1.59))])

def hands():
    views=[]
    keep=np.isin(tags,['Nail','Hand','Edge','Wrap','Guard'])
    for side in (1,-1):
        sel=keep&(V[T[:,0],0]*side>255)
        U,Y,Z=axes*[side,1,1]
        for label,b in [('Palm',[-side*U,Z,Y]),('Back',[side*U,Z,-Y]),('Thumb side',[side*Y,Z,U])]:
            views.append((('Left' if side>0 else 'Right')+'    /    '+label,
                tile(np.array(b),np.array(info['wrist'])*[side,1,1]+Z*77,2.95,404,584,V,T[sel],N[sel],tone[sel])))
    sheet('hands',3,views)
    q=wrap()
    v=np.vstack((q,pole))
    t=np.vstack((ht,pt+len(q)))
    grey=np.r_[tone[hand],np.full(len(pt),.123)]
    views=[]
    for label,az,el in [('Opposition',0,8),('Index side',-67,14),('Knuckles',38,67),('Back',156,15)]:
        views.append((label,tile(basis(az,el),[0,-25,64],3.14,562,475,v,t,normals(v,t),grey)))
    sheet('grip',2,views)

def lineup():
    images=[]
    for name in ('mm6_pfem','mm7_m322','mm6_dru1'):
        if name=='mm7_m322':
            v,t,n,grey=V,T,N,tone
        else:
            m=Model(Glb(R/f'assets_source/worlds/mm6/models/{name}.glb'))
            v,t=mesh(m,m.world({}))
            v*=1000
            n=normals(v,t)
            grey=np.full(len(t),.348)
        print(name,v.min(0),v.max(0),len(t))
        images.append((f'{name}    /    {np.ptp(v[:,2]):.1f} mm',tile(basis(0),[0,0,900],.54,552,1030,v,t,n,grey)))
    sheet('lineup',3,images)

if __name__=='__main__':
    close()
    hands()
    lineup()
