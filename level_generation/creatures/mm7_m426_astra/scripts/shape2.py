"""Final surface pass on the preserved, unbound 1b master. Millimetres throughout."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from mesh import *
from check import topology,check_digits
from body import sections,seat
from mathutils.bvhtree import BVHTree
work=P/'work'
old=work/'s1b_scripts'
sections.update(json.loads((old/'sections.json').read_text()))
marks.update(json.loads((old/'mesh.json').read_text())['marks'])
bpy.ops.wm.open_mainfile(filepath=str(P/'review/before_2/m426_astra.blend'))
ob=bpy.data.objects['M426']
me=ob.data
V.extend(v.co*1000 for v in me.vertices)
F.extend(tuple(f.vertices) for f in me.polygons)
parts.extend(me.materials[f.material_index].name for f in me.polygons)
# The hem turns back inside for 14 cm. Keep the final tucked edge clear of the legs.
for j in reversed(range(len(F))):
    if parts[j]=='Lining':
        del F[j],parts[j]
inner=list(range(4525,4557))+list(range(len(V),len(V)+8))
V.extend(Vector((0,0,0)) for _ in range(8))
for i,j in enumerate(inner):
    V[j]=V[4365+i]*.77+V[4405+i]*.23
join(list(range(4485,4525)),inner,'Lining',True)
creases.update(e.key for e in me.edges if e.use_edge_sharp)
orig=np.array(V)
def ids(*tags):return sorted({k for t,f in zip(parts,F) if t in tags for k in f})
def clamp(x):return max(0,min(1,x))
def lerp(x,xs,ys):return float(np.interp(x,xs,ys))
def face_fit():
    for k in ids('Face'):
        v=V[k]
        x,y,z=v
        a=abs(x)
        if y<-76 and z<1553:
            d=clamp((1553-z)/17)
            v.z+=d*(2.5*exp(-((a-6)/9)**2)-2.5*exp(-((a-19)/8)**2))
            v.y-=d*1.6*exp(-((a-14)/8)**2)
        if y<-110 and 1585<z<1612:
            v.y-=1.55*exp(-((z-1601)/4.5)**2-(a/6.2)**2)+1.4*exp(-((z-1596)/4)**2-((a-13)/4)**2)
            v.z+=.8*exp(-((z-1596)/5)**2-(a/7)**2)
    fair([k for k in ids('Face') if V[k].y<-85 and V[k].z<1549 and abs(V[k].x)<35],.42,3)
    fair([k for k in ids('Face') if V[k].y<-122 and 1589<V[k].z<1608],.31,2)
    for k in set(ids('Face'))&set(ids('Hair')):
        x,y,z=V[k]
        if z>1670 and y<-65:
            a=abs(x)
            V[k].z=1700.2-.0037*a*a-4.1*exp(-(a/6)**2)+.61*sin(x*.32)+.29*cos(.53*x)
def hands():
    base=np.array(sections['base'])
    frame=np.array(sections['axes']).T
    for side,sign in enumerate([1,-1]):
        paths=sections['paths'][5*side:5*side+5]
        mirror=np.array([sign,1,1])
        q=(orig*mirror-base)@frame
        indices=[i for i in ids('Hand') if sign*V[i].x>0 and i not in sections['wrist'][side]]
        p=q.copy()
        for i in indices:
            x,y,z=q[i]
            p[i,2]-=6.9*clamp(z/77)
            p[i,0]-=np.sign(x)*(2.22+3.1*exp(-((z-30)/18)**2))*clamp((abs(x)-6)/27)
            p[i,1]+=clamp((z-9)/20)*clamp((85-z)/30)*(.006*x*x-3)*clamp((4-y)/12)
        for j,path in enumerate(paths):
            root=q[path[0]].mean(0)
            for l,row in enumerate(path):
                if not l and j:continue
                ctr=q[row].mean(0)
                offset=(ctr-root)*.068
                offset[2]-=6.9 if j else 5.2
                offset[0]-=np.sign(root[0])*2.2*clamp((abs(root[0])-6)/27)
                p[row]=q[row]+offset
                if l==len(path)-1:
                    u=ctr-q[path[l-1]].mean(0)
                    u/=np.linalg.norm(u)
                    delta=q[row]-ctr
                    p[row]+=.17*delta-.82*np.outer(delta@u,u)
        for k in indices:V[k]=Vector((base+frame@p[k])*mirror)
def piping():
    for k in ids('Gold'):
        x,y,z=V[k]
        if abs(x)<96 or not 1260<z<1320 or abs(x)>142:continue
        if y<-80:continue
        top=z>1280
        h=1287-.145*y+.001*y*y
        V[k].z=h if top else h-9.85
        if not top:
            a=min((i for i in ids('Skin') if abs(V[i].z-1290)<15),key=lambda i:(V[i].x-x)**2+(V[i].y-y)**2)
            V[k].x=.88*V[a].x+.12*x
            V[k].y=.88*V[a].y+.12*y
def collar():
    # Keep the seam pairs together as the roll follows the slope of the trapezius.
    shell=np.array(sections['cloak'])
    lining=np.array(sections['lining'])
    turn=np.array(sections['turn']).reshape(2,2,4,3)
    pairs=np.vstack([np.column_stack([shell[:7].ravel(),lining[:7].ravel()]),
                     np.column_stack([turn[:,j].ravel() for j in (0,1)])])
    for a,b in pairs:
        x,y,z=orig[a]
        u=abs(x)
        rise=lerp(u,[0,45,65,80,95,110,132,147,165,190],[0,2,17,5,-9,-22,-33,-31,-24,-10])
        w=clamp((z-1380)/48)*clamp((y+108)/47)
        offset=rise*w
        offset+=clamp((u-104)/24)*clamp((z-1330)/54)*lerp(y,[-100,-62,-41,-21,0,17,35,55,80],[0,16,20,13,12,10,7,2,0])*clamp((1460-z)/30)
        if z>1410 and u>105:offset+=clamp((u-105)/25)*clamp((-y-12)/32)*9
        old=orig[b]-orig[a]
        depth=np.linalg.norm(old)
        inward=lerp(z,[1175,1310,1346,1394,1414,1430],[0,15,20,19,12,0])*clamp((133-u)/45)
        if 1170<=z<=1350 and u<98:
            yy=lerp(z,[1170,1346],[126,104])+lerp(u,[0,20,40,60,80,98],[0,-1.7,-1.7,0,3,-8])
            inward=y-yy
        for i in (a,b):
            V[i].z+=offset
            V[i].y-=inward
        for k in (a,b):
            V[k].z+=exp(-((u-61)/14)**2-((y-1)/16)**2)*10
            V[k].z-=exp(-((u-111)/29)**2-((y-2)/39)**2)*2.1
            V[k].z+=clamp((u-131)/25)*clamp((z-1340)/70)*lerp(y,[-70,-34,-10,0,13,35,55,80],[0,2,4,8,6,0,0,0])
        if depth>14:
            V[b]=V[a]+Vector(old*(min(12.5,depth)/depth))
    for k in ids('Arm','Skin'):
        x,y,z=V[k]
        V[k].z-=6.9*exp(-((abs(x)-163)/24)**2-((z-1418)/34)**2)
def hair():
    for j,row in enumerate(sections['fall']):
        for i,k in enumerate(row):
            x,y,z=V[k]
            a=abs(x)
            q=min(i,len(row)-i)/len(row)
            rear=lerp(z,[1210,1250,1275,1314,1358,1396,1416,1442,1458,1478,1497,1516],
                         [0,6,9,10,23.95,19.93,10,-1.93,-1,.46,1.4,.4])
            rim=lerp(z,[1210,1250,1275,1314,1358,1396,1416,1442],[0,8,11,14,20,19,11,0])
            front=rim+clamp((a-20)/44)*lerp(z,[1210,1250,1280,1360,1400,1420,1440],[0,11,11,11,3,1,0])
            front-=lerp(z,[1210,1250,1280,1314,1358,1400,1420],[.75,.65,.1,.15,.27,.87,2.4])
            if j in (7,8):front-=clamp((a-34)/18)*1.5
            if 7<=j<=10 and q>.21:
                front+=clamp((a-63)/12)*lerp(z,[1248,1275,1314,1358],[8,14,7,4])
            V[k].y-=rear+(front-rear)*clamp((q-.17)/.20)
            if j>=10:V[k].z+=clamp((1248-z)/38)*(y-134)*.21
face_fit()
hands()
piping()
collar()
hair()
build(ob)
me['angles']=json.dumps(finish(me,work,True))
# Finish contact rows separately so the collar fit is independent of changes to the portrait.
for k in ids('Face'):
    x,y,z=orig[k]
    if z<1553 and y<-76:
        v=V[k]=Vector(orig[k])
        a=abs(x)
        v.z+=clamp((1553-z)/17)*(.68*exp(-(a/8)**2)-1.0*exp(-((a-14)/9)**2))
        v.y-=clamp((1553-z)/14)*1.8*exp(-((a-14)/10)**2)
        me.vertices[k].co=v/1000
for j,row in enumerate(sections['fall']):
    for i,k in enumerate(row):
        x,y,z=V[k]
        a=abs(x)
        amount=clamp((min(i,len(row)-i)/len(row)-.17)/.20)
        delta=0
        if j<=3:delta=2.4*clamp((50-a)/25)
        if j==7:delta=.95*clamp((45-a)/24)
        if j==8:delta=.93*clamp((38-a)/25)
        if j>=11:delta=1.35
        if j==5:delta=5.1*clamp((a-47)/25)
        V[k].y-=amount*delta
        me.vertices[k].co=V[k]/1000
for k in ids('Skin','Neck'):
    x,y,z=V[k]
    if z<1490:
        u=clamp((abs(x)-60)/13)*exp(-((abs(x)-72)/20)**2-((y+20)/20)**2-((z-1444)/25)**2)
        V[k].x+=np.sign(x)*u*3
        V[k].z+=u*6
        me.vertices[k].co=V[k]/1000
for k in ids('Cloak','Border','Binding'):
    x,y,z=V[k]
    if z>1450:
        V[k].z+=max(0,72-abs(x))*.09*clamp((z-1452)/11)
        me.vertices[k].co=V[k]/1000
for layer in ('cloak','lining'):
    for row,amount in enumerate([12.64,8.,0.]):
        for i in [0,-1,1,-2]:
            k=sections[layer][row][i]
            V[k].y+=amount*(1 if i in (0,-1) else .56)
            me.vertices[k].co=V[k]/1000
for layer in ('cloak','lining'):
    for row,amount in enumerate([5.,2.],2):
        for i in [0,-1,1,-2]:
            k=sections[layer][row][i]
            V[k].z-=amount*(1 if i in (0,-1) else .4)
            me.vertices[k].co=V[k]/1000
me.update()
me['angles']=json.dumps(finish(me,work,True))
# Ease the rim into the neck and fair the cap junction across the old horizontal ring.
for layer in ('cloak','lining'):
    for j,k in enumerate(sections[layer][0]):
        i=min(j,26-j)
        amount=lerp(i,[0,1,2,4,6,9,11],[0,.08,.28,.84,1,.75,0])
        V[k].x-=np.sign(V[k].x)*6*amount
        V[k].z-=3*amount
        # The inside seam follows the trapezius, with a shallower turn at the nape.
        if 1<=i<=11:
            V[k].z-=[2,4,4,2,0,0,4,11,16,8,2][i-1]
            V[k].y+=[2,3,3,2,0,0,-1,-3,-5,-4,-1][i-1]
            if layer=='cloak':V[k].x-=np.sign(V[k].x)*[2,5,7,5,2,0,1,1,2,1,0][i-1]
        me.vertices[k].co=V[k]/1000
seam=[k for k in ids('Hair') if V[k].y>55 and 1494<V[k].z<1660]
fair(seam,.41,4)
for k in seam:me.vertices[k].co=V[k]/1000
me.update()
seat(me,False)
skin=BVHTree.FromPolygons(V,[f for f,tag in zip(F,parts) if tag in ('Neck','Skin')])
for j,k in enumerate(sections['lining'][0]):
    i=min(j,26-j)
    if not 1<=i<=7:continue
    closest,normal,tri,gap=skin.find_nearest(V[k])
    shift=(closest-V[k])*clamp(1-2.65/gap)
    me.vertices[k].co=(V[k]+shift)/1000
    q=sections['cloak'][0][j]
    me.vertices[q].co=(V[q]+shift*.38)/1000
for j,k in enumerate(inner):
    tip=me.vertices[4445+j].co*1000
    tuck=me.vertices[4365+j].co*770+me.vertices[4405+j].co*230
    for m,point in [(4485+j,tip),(k,tuck)]:
        normal=Vector((point.x,point.y+31,0)).normalized()
        ease=clamp((abs(point.x)-167)/75)*clamp((-point.y-45)/48)
        me.vertices[m].co=(point-normal*(11 if m!=k else 15)+Vector((0,8*ease,5 if m!=k else 0)))/1000
# Ease the glabella into the brow heads and round the upper corners of the forehead.
for k in ids('Face','Brow'):
    v=me.vertices[k].co
    x,y,z=v*1000
    if y<-100:
        v.y-=.0018*exp(-((abs(x)-11)/7)**2-((z-1646)/9)**2)
        v.z+=.0015*exp(-((abs(x)-17)/10)**2-((z-1650)/6)**2)
for k in set(ids('Face')) & set(ids('Hair')):
    v=me.vertices[k].co
    x,y,z=v*1000
    if y<-92 and z>1660:
        v.z+=.001*lerp(abs(x),[0,25,32,41,53,60],[0,0,-1,-5,4,0])
me.update()
comb(me)
stats=topology(me)
paths=sections['paths']
stats['digit_branch_sizes']=check_digits(me,[(r[-5],r[-1]) for r in paths])
stats.update(marks=marks,parts=dict(Counter(parts[t.polygon_index] for t in me.loop_triangles)),lengths=[
    np.linalg.norm(np.diff([np.array(V)[row].mean(0) for row in path],axis=0),axis=1).sum() for path in paths[:5]])
(work/'mesh.json').write_text(json.dumps(stats,indent=2,default=float))
np.savez(work/'surface.npz',v=np.array([v.co[:] for v in me.vertices])*1000,tri=[list(t.vertices) for t in me.loop_triangles],
        normals=np.array([c.vector[:] for c in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]],
        tag=[parts[t.polygon_index] for t in me.loop_triangles],tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles])
bpy.data.objects.remove(bpy.data.objects['Staff'],do_unlink=True)
bpy.data.collections.remove(bpy.data.collections['Wand • local frame'])
import wand
wand.make(work)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'m426_astra.blend'))
