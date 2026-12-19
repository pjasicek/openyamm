from mesh import *
from cameras import bust
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
ob=bpy.context.active_object
pole=bpy.data.objects['Staff']
pole.hide_render=True
sc=bpy.context.scene
import ctypes as C
import struct,zlib

preview='full' not in args
clay=C.CDLL(str(work/'clay.so')).drawClay
clay.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
clay.restype=None
# Neutral clay swatches across the skin/hair transition for the review lights.
attr=ob.data.color_attributes.new(name='Clay',type='FLOAT_COLOR',domain='POINT')
shade=np.zeros(len(ob.data.vertices))
count=np.zeros_like(shade)
for f,t in zip(ob.data.polygons,parts):
    value=.075 if t in ('Hair','Beard') else .43
    for k in f.vertices:
        shade[k]+=value
        count[k]+=1
for k,p in enumerate(attr.data):
    value=shade[k]/count[k]
    x,y,z=ob.data.vertices[k].co*1000
    d=1800-z
    y+=12
    if y<-30 and 110<d<200 and abs(x)>23 and abs(x)<76:
        edge=np.interp(-y,[30,49,71,88,102,120,145],[111,124,145,163,173,165,161])
        if abs(x)>32 or d>edge:
            value=.075+.355*np.clip((edge-d+3)/6,0,1)
    if abs(x)>23 and abs(x)<39 and 174<d<195 and y<-85:value=.079
    if y<-72 and 50<d<82 and value>.085:value=.4
    p.color=(value,value,value,1.)

def save(name,img,z):
    # Average covered subpixels only for straight alpha, then write lossless grey + alpha.
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w=np.array(z.shape)//2
    def accum(x):return x.reshape(h,2,w,2).sum((1,3))
    n=accum(z<19)
    value=accum(np.where(z<19,img,0))/np.maximum(1,n)
    rows=np.zeros((h,2*w+1),np.uint8)
    rows[:,1::2]=np.clip(value,0,255)
    rows[:,2::2]=np.round(n*63.75)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,4,0,0,0))
    (work/(name+'.png')).write_bytes(png+chunk(b'IDAT',zlib.compress(rows.tobytes(),3))+chunk(b'IEND',b''))

# Body camera calibration in degrees. The oblique portrait uses a shifted perspective lens.
body_views=[(19.94,-1.95,-.627),(-1.274,4.997,.238),(183.03,-5.76,-.077),
            (88.68,.77,.273),(-90.50324,-3.127,-0.16522)]
def view(name,angle,centre,span,res=720,width=None,axes=None):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    h,w=2*res,2*(width or res)
    image=np.zeros((h,w),np.float32)
    depth=np.full_like(image,20.)
    b=c=0
    if name[:2].isdigit() and int(name[:2])<5:
        angle,b,c=body_views[int(name[:2])]
    t,b,c=np.radians([angle,b,c])
    d=Vector((sin(t)*cos(b),-cos(t)*cos(b),sin(b)))
    u=Vector((cos(t),sin(t),0))
    up=d.cross(u)
    if axes:
        d,up=axes
        u=up.cross(d).normalized()
        up=d.cross(u)
    basis=np.array([u,up,d]).T
    for o in sc.objects:
        if o.type!='MESH' or o.hide_render:continue
        obj=o.evaluated_get(deps)
        me=obj.data
        transform=np.array(obj.matrix_world)
        R=transform[:3,:3].T@basis
        v=np.array([p.co for p in me.vertices])@R+(transform[:3,3]-centre)@basis
        x,y,z=v.T
        if name.startswith('00_'):
            scale=1/(1-.14752*z)
            x=(x-.32349)*scale+.32349
            y=(y-.71337)*scale+.71337
        if name.startswith('04_'):
            scale=1/(1-(0.0324813)*z)
            x=(x-(0.037269))*scale+(0.037269)
            y=(y-(-0.18852))*scale+(-0.18852)
        px=max(w,h)/span
        q=np.stack((w/2+(x*cos(c)+y*sin(c))*px,h/2-(y*cos(c)-x*sin(c))*px,4-z),1)
        loops=np.array([t.loops[:] for t in me.loop_triangles])
        tri=np.array([t.vertices[:] for t in me.loop_triangles])
        face=np.array([t.polygon_index for t in me.loop_triangles])
        n=np.array([p.vector for p in me.corner_normals])@R
        m=np.array([f.material_index for f in me.polygons])[face]
        tone=np.array([mat.diffuse_color[0] for mat in me.materials])[m,None]
        if 'Clay' in me.color_attributes:
            light=np.array([p.color[0] for p in me.color_attributes['Clay'].data])
            transition=np.array([mat.name in ('Face','Neck','Hair','Beard','Ear') for mat in me.materials])
            tone=np.where(transition[m,None],light[tri],tone)
        key=np.maximum(0,n@[-.50,.52,.692])
        rim=np.maximum(0,n@[.74,.40,-.54])
        g=(58+124*key+76*rim**2+44*np.maximum(0,n[:,2]))[loops]*(tone/.42)**.40
        p=np.ascontiguousarray(np.dstack((q[tri],g)),np.float32)
        if axes:p=p[np.abs(z[tri].mean(1))<.15]
        clay(w,h,image.ctypes.data,depth.ctypes.data,len(p),p.ctypes.data)
    for radius in (5,17,36):
        for axis in (0,1):
            for delta in (-radius,radius):
                gap=depth-np.roll(depth,delta,axis)
                image-=np.clip(gap*max(h,w)/span*.46,0,3.8)*(gap<.16)
    save(name,image,depth)
    print(name,flush=True)

def figures():
    master=ob.data
    if 'collar' in args:
        view('collar',-24,(0,0,1.528),.53,800 if preview else 1152)
    for p in sorted((P/'references_hd').glob('[01]*.png')):
        i=int(p.name[:2])
        if args and p.name[:2] not in args:continue
        if i<5:
            view(p.stem,body_views[i][0],(0,0,.9),1.96,960 if preview else 1536,704 if preview else 1120)
        else:
            angle,s,c,h,depth=bust[i]
            u=Vector((cos(radians(angle)),sin(radians(angle)),0))
            aim=Vector((0,-.027,1.80-(627-h)/s/1000))+u*(627-c)/s/1000
            # The supplied portraits have a horizontal studio bust cut, above the shoulders.
            ob.data=master.copy()
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            normals=[n.vector.copy() for n in master.corner_normals]
            source=bm.loops.layers.int.new("source_corner")
            for f in bm.faces:
                for loop,index in zip(f.loops,master.polygons[f.index].loop_indices):loop[source]=index
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if parts[f.index] in ('Collar','Mantle','Lining','Binding')],context='FACES')
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                    plane_co=(0,0,1.80-depth*.001),plane_no=(0,0,1),clear_inner=True)
            corner=[normals[loop[source]] for f in bm.faces for loop in f.loops]
            bm.to_mesh(ob.data)
            ob.data.normals_split_custom_set(corner)
            bm.free()
            view(p.stem,angle,aim,1.254/s,500 if preview else 1254)
            ob.data=master
