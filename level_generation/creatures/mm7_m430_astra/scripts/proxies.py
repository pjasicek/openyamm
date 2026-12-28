"""Render the existing four levels from the fitted GLB."""
import pose
from boards import cap
rows=[]
sequence=[]
for l in range(4):
    pose.read(l)
    x=pose.motion('Standing')[1](0)
    y=pose.motion('Attack')[1](18)
    for clip,keys,angle in [('Running',[0,5,11,16],-90),('Death',[16,27,34,44],0)]:
        t,skin,q,w=pose.motion(clip)
        row=[]
        for i in keys:
            v=skin(i)
            r,u,d=pose.fast.view_axes(angle,0)
            a,b=v@r,v@u
            center=r*(a.min()+a.max())*.5+u*(b.min()+b.max())*.5
            size=max(a.max()-a.min(),b.max()-b.min())*1.04
            row.append(cap(pose.pic(v,angle,0,center,size,352),f'LOD{l}    {clip}    {i}'))
        sequence.append(row)
    rows.append([cap(pose.pic(x,a,0,(0,0,.89),1.87,380),f'LOD{l}    {a}°') for a in (0,-90,90,180)]+
                [cap(pose.pic(y,-90,0,(0,-.4,.85),2.40,380),'Strike'),
                 cap(pose.pic(x,0,-55,(0,0,.06),1.10,380),'Floor')])
pose.tile(rows,'proxies')
pose.tile(sequence,'proxy_motion')
