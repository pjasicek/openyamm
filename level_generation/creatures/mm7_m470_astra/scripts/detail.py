"""Compare the two unposed surfaces and the corresponding poses in the two exports."""
from posed import *

detail=np.load(W/'detail_surface.npz')
assert len(detail['v'])>50000 and len(F)<=12000
views=[]
for close in (False,True):
    for name,v,f in [('Game',V,F),('Detailed',detail['v'],detail['f'])]:
        basis=A([[1,0,0],[0,0,1],[0,-1,0]])
        points=v@basis
        normals=fast.vnormals(points,f)
        grey=np.full((len(f),3),.52)
        def panel(label,a,at,h,el=4):
            use=np.ones(len(f),bool)
            if 'hand' in label:
                x,y,z=v[f].mean(1).T
                x*=np.sign(at[0])
                use=(y<1.17)&((x>.235)|((x>.165)&(z>.079)&(y>.81)))
            im=fast.draw(points,f[use],grey[use],a,el,A(at)@basis,h,720,N=normals)
            pic=Image.fromarray((im*255).astype('uint8')).crop((120,0,600,720))
            views.append((pic,f'{name}    {label}    {a}°'))
        if not close:
            for a in [0,-44,-90,180]:panel('bind pose',a,[0,.87,.02],1.90)
        else:
            for a in [0,-54]:panel('skull and neck',a,[0,1.539,.039],.538)
            for s in [-1,1]:
                panel('right hand, back' if s<0 else 'left hand, palm',-90-25*s,[s*.328,.84,.05],.43,2)
board('detailed',views,4)
_,w=g.world('Standing')
x=skin(w,0)
board('face_1m',[(draw(x,a,0,[0,1.555,.041],.438,640,1.),f'Standing    1 m    {a}°') for a in [0,-45,-90]],3)
board('feet',[(draw(x,a,13,[s*.174,.082,.055],.49,462),f'{k} foot    {a}°')
              for k,s in [('R',-1),('L',1)] for a in (s*42,s*92)],2)

def compare(key,path,ncols,rows,cols):
    views=[]
    for row in rows:
        for folder,label in [('stopA','Before'),('stopA2','After')]:
            im=Image.open(OUT.parent/folder/(path+'.png'))
            cw=im.width//ncols
            ch=im.height//(5 if path=='shoulders' else 1)
            assert ch==cw+24 or path=='first'
            for i,angle in cols:
                crop=im.crop((i*cw,row*ch+24,(i+1)*cw,(row+1)*ch))
                title=f'{label}    {angle}°'
                if path=='shoulders':title+=f'    Attack f{12 if row==0 else 19}'
                views.append((crop,title))
    board('compare_'+key,views,2 if len(cols)==1 else len(cols))

compare('face','head',4,[0],[(0,0),(1,-43),(2,-90)])
compare('profile','first',5,[0],[(2,-90)])
compare('shoulders','shoulders',5,[0,2],[(0,0),(1,-45),(2,45),(3,-90),(4,90)])
