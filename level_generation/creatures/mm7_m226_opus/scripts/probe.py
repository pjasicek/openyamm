"""Prints joints and the trunk's widths, to place the hard parts."""
exec(open(__file__.replace('probe.py','helpers.py')).read())
for k in ('neck01','head','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','toe2-1.L','spine05','spine04','spine03','spine02','spine01'): print(k,J[k][0].round(3))
for z in np.arange(.9,1.56,.04):
    r=[BV.ray_cast(Vector((0,0,z))+Vector(d)*.5,-Vector(d),.6) for d in ((0,-1,0),(0,1,0))]; q=[BV.ray_cast(Vector((x,0,2)),Vector((0,0,-1)))[0] for x in (.08,.12,.16,.2,.24,.28)]
    print(round(z,2),'front',r[0][0].y.__round__(3) if r[0][0] else None,'back',r[1][0].y.__round__(3) if r[1][0] else None)
for x in (.06,.08,.1,.12,.14,.16,.18,.2,.22,.24,.26,.28,.3): h=BV.ray_cast(Vector((x,0,1.52)),Vector((0,0,-1)))[0]; print('top at x',x,round(h.z,3) if h else None)
