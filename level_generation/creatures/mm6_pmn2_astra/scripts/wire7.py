"""Front mesh with staff, reverse shadow casters, and the staff profiles. Hidden lines use the review depth buffer."""
from reels6 import P,Player,Image,ImageDraw,font,np,clay,Glb,Model
folder=P/'export/s7'
def wire(v,f,w,h,angle,ink):
    # Three barycentric passes measure distance to each of the visible triangle's edges.
    a=np.deg2rad(angle)
    rot=np.array([[np.cos(a),0,-np.sin(a)],[np.sin(a),0,np.cos(a)],[0,-1,0]])
    q=v@rot
    q-=(q.max(0)+q.min(0))/2
    ss=2
    W,H=w*ss,h*ss
    q[:,:2]*=.94*min(W/np.ptp(q[:,0]),H/np.ptp(q[:,1]))
    q+=[W/2,H/2,4]
    corners=q[f]
    sides=np.roll(corners,1,1)-np.roll(corners,-1,1)
    a,b,c=corners.transpose(1,0,2)
    area=np.abs(np.linalg.det(np.stack([b[:,:2]-a[:,:2],c[:,:2]-a[:,:2]],axis=1)))
    alt=area[:,None]/np.maximum(np.linalg.norm(sides[:,:,:2],axis=2),1e-10)
    data=np.zeros((len(f),3,4),dtype='f')
    data[:,:,:3]=corners
    depth=np.empty((H,W),dtype='f')
    layer=np.empty_like(depth)
    edge=np.full_like(depth,1e6)
    for i in range(3):
        data[:,:,3]=0
        data[:,i,3]=alt[:,i]
        depth.fill(20)
        layer.fill(1e6)
        clay(W,H,layer.ctypes.data,depth.ctypes.data,len(f),data.ctypes.data)
        np.minimum(edge,layer,out=edge)
    mask=depth<20
    tex=np.full((H,W,3),[27,41,54],dtype='u1')
    strength=np.clip((.46*ss+.5-edge[mask]),0,1)
    tex[mask]=np.array([35,62,75])+strength[:,None]*ink
    return Image.fromarray(tex).resize((w,h),Image.Resampling.LANCZOS)
width,height=820,1420
sheet=Image.new('RGB',(width*5+10,height*2+166),'#101a24')
d=ImageDraw.Draw(sheet)
d.text((24,12),'FREE HAVEN    /    MAGE     •     07     /     Wireframes',font=font(31,True))
d.text((1220,17),'Top     /     Standing with the matching staff on its socket               Bottom     /     Caster from the rear and separate staff profile',font=font(23))
for j,(version,level) in enumerate([('A',0),('B',0),('B',1),('B',2),('B',3)]):
    path=folder/version/'mm6_pmn2_astra.glb'
    prop=Glb(folder/'mm6_pmn2_staff_astra.glb')
    prop.json['nodes'][0]['mesh']=level
    prop.json['meshes'][level]['name']='Ash'
    ash=Model(prop).primitives[0]
    x=j*width+6
    v=ash['positions']
    f=ash['triangles']
    for row in range(2):
        mesh=Player(path,mesh=level+4*row)
        points=mesh.pose('Standing',0)
        faces=mesh.tri
        if not row:
            m=mesh.body
            slot=next(i for i,node in enumerate(m.glb.json['nodes']) if node['name']=='Staff')
            mat=m.world(m.sample('Standing',0))[slot]
            pole=(v@mat[:3,:3].T+mat[:3,3])[:,[0,2,1]]*[1,-1,1]
            faces=np.vstack([faces,f+len(points)])
            points=np.vstack([points,pole])
            title=(version if not level else 'A + B')+f'    /    LOD {level}      •      Mage {len(mesh.tri):,}      ·      Staff {len(f):,}'
            d.rectangle((x,65,x+width-7,124),fill='#1d4554')
            d.text((x+width/2,93),title,anchor='mm',font=font(25,True))
        w=width-7-105*row
        y=131+row*height
        sheet.paste(wire(points,faces,w,height-8,161 if row else 15,[174,129,73] if row else [112,164,161]),(x,y))
        if row:
            profile=v[:,[0,2,1]]*[1,-1,1]
            sheet.paste(wire(profile,f,101,height-8,90,[200,169,100]),(x+w+3,y))
sheet.save(P/'review/s7/wireframes.png')
