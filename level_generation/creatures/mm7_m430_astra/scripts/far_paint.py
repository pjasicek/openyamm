"""Resample the painted high level by closest triangle in the same part, including the lining and finger nails."""
from finish_paint import *
from functools import lru_cache
@lru_cache(None)
def source(name,level):
    uv=np.load(W/'frozen'/(name+'.npz'))
    maps=[np.array(Image.open(tex/f'{name}_BaseColor.png'))]
    maps[0]=gaussian_filter(maps[0].astype('f'),([0,.78,1.52,2.4][level],)*2+(0,))
    if name!='Arm':maps.append(np.array(Image.open(tex/f'{name}_Mask.png'))[:,:,None])
    return np.dstack(maps)
def render(level,arm):
    name=('Arm' if arm else 'Body')+str(level)
    u=np.load(W/'frozen'/(name+'.npz'))
    surface=np.load(W/f'surface{level}.npz')
    size=int(u['size'])
    y,x,own,bary=lookup(u['uv'],size)
    fi=u['fid'][own]
    p=np.einsum('ij,ijk->ik',bary,surface['v'][surface['f'][fi]])
    parts=surface['labels'][fi]
    rgba=np.zeros((len(p),3 if arm else 4))
    done=np.zeros(len(p),bool)
    for group in (['Arm'] if arm else ['Head','Body']):
        src=np.load(W/'frozen'/(group+'.npz'))
        uv=src['uv'];fid=src['fid']
        atlas=source(group,level)
        for label in np.unique(parts):
            # At distance the rounded hair volume also represents the locks removed by reduction.
            sample='Hair' if label=='Underhair' and level>=2 else label
            ix=np.flatnonzero(labels[fid]==sample)
            if not len(ix):continue
            k=parts==label
            tree=Tree(bind,tri[fid[ix]])
            _,i,_,b,_=tree.near(p[k])
            assert (i>=0).all()
            hit=np.einsum('ij,ijk->ik',b,uv[ix[i]])
            coords=(hit*len(atlas)-.5).T[::-1]
            rgba[k]=np.stack([map_coordinates(ch,coords,order=1,mode='nearest') for ch in atlas.transpose(2,0,1)],1)
            done[k]=True
    assert done.all(),np.unique(parts[~done])
    if not arm and level>=2:
        X,Y,Z=p.T
        def blend(k,w,color):
            rgba[k,:3]+=w[k,None]*(color[k]-rgba[k,:3])
        # Fill the missing silver locks across the exposed volume and back of the reduced skull.
        silver=188+15*np.cos(351*X+12*Z)+13*np.cos(148*X-15*Z)-14*ss(1.65,1.738,Z)
        ny=np.einsum('ij,ij->i',bary,surface['n'][:,1][surface['f'][fi]])
        inside=ss(.24,-.36,ny)*ss(.104,.035,Y)*ss(1.4,1.49,Z)
        hair=(silver*(1-.66*inside))[:,None]*[1.02,1,.97]
        blend(parts=='Underhair',np.ones(len(X)),hair)
        blend(parts=='Hair',.36+.56*inside,hair)
        skull=np.isin(parts,['Skull','Ear'])
        side=np.maximum(ss(.046,.068,abs(X)),ss(-.139,-.086,Y))
        bone=(177+13*np.cos(37*Z+23*Y))[:,None]*[1,1.01,.944]
        blend(skull,side*(.57 if level==2 else .85),bone)
        blend(parts=='Throat',ss(1.492,1.56,Z)*.88,bone*.88)
        blend(skull,ss(-.012,.025,Y)*ss(1.739,1.68,Z),silver[:,None]*[1.02,1,.97])
        # Preserve the two dark side masses in front elevation after the strands drop out.
        frame=ss(.063,.082,abs(X))*ss(1.475,1.53,Z)*ss(1.683,1.60,Z)*ss(-.088,-.024,Y)
        blend(skull,frame*ss(.02,-.52,ny),(65+9*np.sin(227*X+21*Z))[:,None]*[1.02,1,.97])
        fringe=np.isin(parts,['Hair','Underhair'])
        jaw=ss(.044,.075,abs(X))*ss(.07,.01,Y)*ss(.36,-.26,ny)*ss(1.43,1.51,Z)
        blend(fringe,jaw,(56+9*np.sin(208*X+28*Z))[:,None]*[1.02,1,.97])
        if level==3:
            # One texel can span a lid and the socket. Filter the two together in head space.
            u=(abs(X)-.031)/.022
            v=(Z-1.656)/.021+.13*u
            eye=ss(2.03,.22,np.hypot(u,v))
            rim=ss(2.15,1.38,np.hypot(u,v))*ss(-.103,-.147,Y)
            blend(skull|(parts=='Socket'),rim,(148-106*eye)[:,None]*[1,1,.95])
            blend(parts=='Socket',np.full(len(X),.53),np.full((len(X),3),52))
            nose=ss(.032,.009,np.hypot(X,.8*(Z-1.606)))*ss(-.146,-.17,Y)
            blend(skull|(parts=='Nose'),nose*.82,np.full((len(X),3),63))
    pad=gutter(size,y,x)
    write(name,'BaseColor',size,y,x,rgba[:,:3],pad)
    if not arm:write(name,'Mask',size,y,x,rgba[:,3],pad)
    print(name,len(fi),'of',size**2,flush=True)
for level in range(1,4):
    for arm in [False,True]:render(level,arm)
