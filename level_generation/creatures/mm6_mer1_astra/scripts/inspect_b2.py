from compare_final import *

def far():
    items=[]
    for l in range(4):
        for az in (0,-90,180):
            for size,at in [(.418,(0,-.024,1.565)),(.701,(0,-.002,.341))]:
                im=levelview(l,'Standing',0,az,0,res=256,ss=2,at=at,size=size)
                items.append((f'LOD{l}   {az}°',pic(im)))
    board('far','Head and hem   /   magnified at each level',items,6)
def hands():
    items=[]
    for side in ['R_','L_']:
        m=posed('Standing')[0]
        w=scene(m)
        for az in [0,-50 if side=='R_' else 50,57 if side=='R_' else -57]:
            at=joint(m,side+'Hand')*.001+[0,-.016,-.081]
            im=rast.view(w*.001,allfaces,az=az,res=360,ss=2,at=at,size=.202)
            items.append((side[0]+f'    {az}°',pic(im)))
    m=posed('Attack')[23]
    h=m[ids.index('B_R_Hand')]
    local=(scene(m)-h[:3,3])@h[:3,:3]
    for az,el in [(-90,0),(90,-11),(43,26)]:
        im=rast.view(local*.001,allfaces,az=az,res=360,ss=2,el=el,at=(.028,0,-.074),size=.246)
        items.append((f'R    frame 23    {az}°',pic(im)))
    board('grey','Unpainted    /    relaxed, then impact',items,3)
def stored():
    items=[]
    m=posed('Standing')[0]
    assert all(not mat.get('doubleSided') for obj in (g,stick) for mat in obj.j['materials'])
    for l in range(4):
        v,b,f,j,w=level_data(l)
        n=np.zeros_like(v)
        for pr in g.j['meshes'][l]['primitives']:
            q=np.load(P/f"work/frozen/{g.j['materials'][pr['material']]['name'].split('_')[0]}.npz")
            n[q['original'][q['f']]]=g.acc(pr['attributes']['NORMAL'])[g.acc(pr['indices']).reshape(-1,3)]@C.T
        n=unit(np.einsum('vk,vkab,vb->va',w,posemat(m)[j,:3,:3],n))
        n=np.r_[n,rast.vnorm(b,f[(f>=len(v)).all(1)]-len(v))@m[ids.index('Club'),:3,:3].T]
        world=body(l,m)
        a,b,c=world[f].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        for az in (0,-90,180):
            # The GLBs are single sided. Cull before the depth test, as in ModelRenderer.
            angle=np.deg2rad(az)
            facing=normals@[np.sin(angle),-np.cos(angle),0]
            front=np.flatnonzero(facing>0)
            for size,at in [(.418,(0,-.024,1.565)),(.701,(0,-.002,.341))]:
                opts=dict(res=256,ss=2,at=at,size=size,n=n,buffers=True)
                im,ids1,_,_=textured.render(world,f[front],g,stick,az,level=l,selection=front,**opts)
                if l==2 and az==0 and size==.418:
                    both,ids0,_,_=levelview(l,'Standing',0,az,0,**opts)
                    k=ids0[276,240]
                    mask=ids0==k
                    assert facing[k]<0 and np.all(ids1[mask]>=0)
                    print('LOD2 underside',k,'facing',round(facing[k]/np.linalg.norm(normals[k]),3),
                          'covered samples',mask.sum(),'replaced by',np.unique(front[ids1[mask]]))
                    for key,img in [('both',both),('single',im)]:
                        pic(img).crop((86,104,170,164)).resize((420,300),Image.Resampling.NEAREST).save(A/f'{key}.png')
                items.append((f'LOD{l}   {az}°',pic(im)))
    board('stored','Head and hem   /   exported vertex normals, single-sided materials',items,6)
def rim():
    # Probe the middle and both edges of the braid along every outer panel,
    # including front and rear seam vertices, on the masks read from the GLB.
    with (A/'trim.tsv').open('w') as stream:
        print('level','samples','maximum_wool_mask','green_pixels',sep='\t',file=stream)
        for l in [1,2,3]:
            q=np.load(P/f'work/frozen/Far{l}.npz')
            mask=q['lab']=='Robe'
            v=q['original'][q['f'][mask]]
            step=18 if l==1 else 12
            rings=np.arange(0,15,2) if step==18 else np.array([0,3,5,8,10,13])
            row=rings[(v-v.min())//step]
            # Sample every triangle using the same fixed grid in barycentric space.
            w=np.array([[a,b,60-a-b] for a in range(61) for b in range(61-a)])/60
            h=row@w.T
            ii,jj=np.where((h>7.5)&(h<10.36))
            uv=np.einsum('ij,ijk->ik',w[jj],q['uv'][mask][ii])
            material=g.j['meshes'][l]['primitives'][0]['material']
            ramp=g.j['materials'][material]['extras']['openyamm_region_mask']['index']
            m=textured.sample(textured.image(g,ramp),uv)[:,0]
            r,green,b=textured.sample(textured.color(g,material),uv).T
            print(l,len(m),m.max(),sum(green>r),sep='\t',file=stream)
            assert not (green>r).any()
def test():
    im=draw(scene(posed('Standing')[0]),0,res=640,ss=2,at=(0,-.112,1.622),size=.141,persp=1)
    pic(im).save(P/'work/tmp/lids.jpg',quality=98)
    # Check for a second patch of exposed cornea above the upper lid.
    from scipy.ndimage import label
    out=[]
    for az in (0,-23,23):
        w=scene(posed('Standing')[0])
        im,ix,_,_=draw(w,az,res=720,ss=1,at=(0,-.112,1.622),size=.141,persp=1,buffers=True)
        for side in ('R','L'):
            blobs,n=label((ix>=0)&(lab[F[ix,0]]==side+'Eye'))
            area=sorted(np.bincount(blobs.ravel())[1:],reverse=True)
            assert len(area)==1,(az,side,area)
            out.append((az,side,int(area[0])))
            print(az,side,area)
    (A/'lids.txt').write_text('\n'.join(map(str,out))+'\n')
    for run,name in [('faces','01-face_1'),('day','01-close'),('lod3','01-close')]:
        im=Image.open(A/f'game/{run}/{name}.png').convert('RGB')
        if run=='faces':im=im.crop((525,325,1075,875))
        im.thumbnail((980,700))
        im.save(P/f'work/tmp/test_{run}.jpg',quality=97)
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
