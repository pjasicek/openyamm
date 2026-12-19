"""One world unit scale throughout the row, no individual height normalization."""
from study import *

def comparisons():
    ob.hide_render=True
    pole.hide_render=False
    for part,z,span in [('top',1.64,.302),('grip',1.01,.36),('foot',.087,.208)]:
        view('staff_'+part,7,(-.61,0,z),span,560,360)
    pole.hide_render=True
    scales=dict(pfem=106.6034,gua=107.27,pman_v2=101.19956,cle=110,pmn2=99.944016,
                figc=126.027899,sor1=106.121,astra=106.121)
    for name,scale in scales.items():
        if name=='astra':
            ob.hide_render=False
            pole.location=(-.309,-.313,1.05)
            pole.hide_render=False
            item=ob
            item.data.vertices.foreach_set('co',(np.load(work/'standing.npy')*.001).astype('f').ravel())
            item.data.update()
        else:
            data=np.load(work/(name+'.npz'))
            item=geometry(name,data['v'],data['tri'],'Face')
            b=bmesh.new()
            b.from_mesh(item.data)
            bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.000004)
            b.to_mesh(item.data)
            b.free()
            for f in item.data.polygons:f.use_smooth=True
        view('row_'+name,0,(0,0,116/scale),243/scale,830,454)
        if name in ('cle','pmn2','astra'):
            centre={'cle':(0,-.045,1.442),'pmn2':(.01,-.072,1.649),'astra':(0,-.018,1.553)}[name]
            for distance in [1,1.5]:
                view(f'near_{name}_{distance}',26,centre,.352*distance,590,distance=distance)
        item.hide_render=True
