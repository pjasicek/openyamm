"""High and game surfaces in the same bind. Game vertices, props and socket are read from the GLBs."""
from view import *
from audit import select
socket=np.linalg.inv(ib[bone.index('Sword')])
v=np.vstack([a['POSITION'],b['POSITION']@socket[:3,:3].T+socket[:3,3]])@C.T
normals=np.vstack([a['NORMAL'],b['NORMAL']@socket[:3,:3].T])@C.T
game=(v,normals)
replaced=select('Rope|Torso|Skull|L arm|R arm|Thumb|Palm|Digit1|Digit2|Digit3|Digit4|Seat|L trouser|R trouser|L heel|R heel|L toes|R toes|L foot|R foot')
vertices=[v];vec=[normals];faces=[tri[~replaced[tri].any(1)]]
for name in ['skin','footL','footR','pants','rope']:
    q=np.load(W/(name+'_high.npz'))
    faces.append(q['f']+sum(map(len,vertices)))
    vertices.append(q['v']);vec.append(q['n'])
    print(name,len(q['v']),len(q['f']))
high=(np.vstack(vertices),np.vstack(vec))
hi=np.ascontiguousarray(np.vstack(faces),'i4')
assert hi.max()<len(high[0])
board=Image.new('RGB',(4*560,2*856+2*510),bg)
for row,(model,f,title) in enumerate([(high,hi,'Sculpt'),(game,tri,'GLB')]):
    for i,angle in enumerate([0,-45,-90,180]):
        x=i*560;y=row*856
        draw(board,x+14,y+8,f'{title}     {angle:+}°',18,gold)
        board.paste(render(model,angle,0,(0,0,.867),1.84,815,560,aa=2,mode='stone',faces=f),(x,y+34))
    for i,(angle,el,center,extent,label) in enumerate([
        (0,0,(0,-.045,1.617),.316,'Head'),
        (-39,0,(0,-.045,1.617),.316,'Head'),
        (55,8,socket[:3,3]@C.T,.30,'Left hand'),
        (-44,-7,(-.36,0,1.057),.31,'Right stump')]):
        x=i*560;y=1712+row*510
        draw(board,x+14,y+8,f'{title}    /    {label}',17,gold)
        board.paste(render(model,angle,el,center,extent,471,560,aa=2,mode='stone',faces=f),(x,y+34))
board.save(D/'detailed.png')
im=Image.new('RGB',(3*684,750),bg)
center=point('Standing','B_Head',0)+[0,-.045,.065]
for i,angle in enumerate([0,-38,55]):
    draw(im,684*i+16,10,f'GLB    /    1 m    /    {angle:+}°',18,gold)
    im.paste(render(pose('Standing',0),angle,0,center,.35,710,684,dist=1.,aa=2),(684*i,40))
im.save(D/'one_metre.png')
