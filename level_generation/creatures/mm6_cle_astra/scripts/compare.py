"""Game-unit lineup and inside study."""
from trials import *
def reference(name,x,factor):
    data=np.load(work/(name+'.npz'))
    v=data['v'].copy()
    v[:,2]-=v[:,2].min()
    item=geometry(name,v*factor/(110*scale),data['tri'],'Tunic')
    bm=bmesh.new()
    bm.from_mesh(item.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(item.data)
    bm.free()
    item.location.x=x
    return item

attach()
from trials import staff
# Show the unrigged master at character scale.
comparison=[]
comparison.append(reference('pfem',-1.42,106.6034))
comparison.append(reference('pman',-.51,101.19956))
comparison.append(reference('gua',1.45,107.27))
ob.location.x=.4
view('lineup',0,(0,0,1.005),4.09,900,1656)
for item in comparison:item.hide_render=True
ob.location.x=.53
old=reference('cle',-.51,110.)
view('comparison',0,(0,0,.89),2.235,1024,1184)
old.hide_render=True
ob.location.x=0
# Solo the contiguous cloak component with its trim and insignia.
bm=bmesh.new()
bm.from_mesh(ob.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if parts[f.index] not in
    ('Collar','Cloak','Piping','Inner','Ankh')],context='FACES')
bm.to_mesh(ob.data)
bm.free()
view('inside',-14,(0,.07,.83),1.69,960,664)
ob.hide_render=True
staff.hide_render=False
staff.location=(0,0,1.082/scale)
view('staff',-12,(0,0,.89),1.92,1088,202)
view('finial',-16,(0,0,1.605),.39,752,556)
