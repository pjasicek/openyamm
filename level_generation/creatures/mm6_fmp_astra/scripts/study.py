"""Disposable fit tests after saving the unposed master. Nothing here goes into the blend."""
from arms import base,across,normal,h
from render import *

sides=['left','right']
basis=np.array([across,normal,h]).T
signs=[np.ones(3),np.array([-1,1,1])]
def world(side,p):
    return Vector((np.array(p)@basis.T+base[:])*signs[side]/1000)

def closeup(i,name,centre,span,d,up=(0,0,-1)):
    def axis(q):return Vector((basis@q)*signs[i]).normalized()
    view(name+'_'+sides[i],0,world(i,centre),span,570 if preview else 720,axes=(axis(d),axis(up)))

def geometry(name,v,f,material):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.materials.append(bpy.data.materials[material])
    me.update()
    item=bpy.data.objects.new(name,me)
    sc.collection.objects.link(item)
    return item

def study():
    for s in range(2):
        for name,d in [('back',(0,1,0)),('palm',(0,-1,0)),('side',(-1,0,0))]:
            closeup(s,'open_'+name,(-5,-9,89),.226,d)
