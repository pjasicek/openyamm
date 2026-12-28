"""High-detail surfaces posed by the exported skeleton. All other views use the GLBs."""
from boards import *
def detailed():
    model=Model(new)
    skin=np.load(P/'work/Detailed.npz')
    oak=np.load(P/'work/Oak.npz')
    model.count=len(skin['v'])
    model.v=np.vstack((skin['v'],oak['v']))/1000
    model.f=np.vstack((skin['f'],oak['f']+model.count))
    model.j=np.vstack((skin['j'],np.full_like(oak['j'],len(model.names))))
    model.w=np.vstack((skin['w'],np.tile([1,0,0,0],(len(oak['v']),1))))
    assert np.allclose(model.w.sum(1),1)
    model.n=np.zeros_like(model.v)
    a,b,c=model.v[model.f].transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    for k in range(3):np.add.at(model.n,model.f[:,k],n)
    model.n=unit(model.n)
    model.rgb=np.full_like(model.v,182)
    model.owner=np.append(model.names,'Club')[model.j[np.arange(len(model.v)),model.w.argmax(1)]]
    return model
def close(model,a,w,h,body=False,clay=True):
    v=model.pose('Standing',0)[0][np.isin(model.owner,['B_Head','Jaw'])]
    center=(v.min(0)+v.max(0))/2
    if body:center=[0,1.055,.086]
    return model.draw('Standing',0,a,(w,h),1.16 if body else .57,center,clay=clay,persp=0 if body else 1,exclude=True)
high=detailed()
sets=[models[0],m,high]
w=455;h=502
im=board(w*4,3*(2*h+31),'440    /    Grey study    ·    four views, face at 1 m and hands',
    'Installed    /    Astra game mesh    /    Detailed skin and gear posed on the exported rig    ·    same standing height and lens')
for j,(model,title) in enumerate(zip(sets,['Installed','Astra game mesh','Detailed'])):
    y=72+j*(2*h+31)
    text(im,12,y+4,title,18,sand)
    for k,a in enumerate((0,45,90,180)):
        tile(im,figure(model,a,w-2,h,True),w*k,y+30)
    for k,a in enumerate([0,44]):
        tile(im,close(model,a,w-2,h-4),w*k,y+h+32)
    for k,side in enumerate('LR'):
        tile(im,hand(model,'Standing',0,side,65 if k else -112,w-2,True,True),w*(k+2),y+h+61)
im.save(OUT/'detailed.png')
print('detailed',flush=True)
before=Model(P/'work/a2')
w=456;h=430
im=board(w*3,h*6+36,'440    /    Head and trunk    ·    second and third pass',
         'Face at 1 m    /    chest and back    /    profile and quarter    ·    standing')
for j,(model,title) in enumerate(zip([models[0],before,m],['Installed','Astra A2','Astra S5'])):
    x=j*w
    text(im,x+8,78,title,18,sand)
    for k,a in enumerate((0,45,0,180,90,135)):
        tile(im,close(model,a,w-2,h-2,k>1),x,106+k*h)

save(im,'before_after')
im=board(3*w,3*h+34,'440    /    Bare feet and shin plates','Installed    /    Astra game mesh    /    Detailed   ·   Standing, right foot')
for j,model in enumerate(sets):
    p=model.world('Standing')[1]['B_R_Foot'][0,:3,3]
    for k,(az,e) in enumerate([(0,23),(74,12),(-22,61)]):
        foot=np.char.startswith(model.owner,'B_R_')&np.array([any(s in q for s in ('Calf','Toe','Foot')) for q in model.owner])
        tile(im,model.draw('Standing',0,az,(w-2,h-2),.68,p+[0,.047,.093],elev=e,show=foot,clay=j==2),w*j,72+h*k)
save(im,'feet')

im=board(5*394,4*418+28,'440    /    Pelvis and shoulder coverage at distance',
         'Installed source    /    Astra body and club LOD0 through 3    ·    enlarged, preview colours')
for j,model in enumerate([models[0],m,*[Model(new,lod) for lod in range(1,4)]]):
    x=394*j
    text(im,x+8,74,'Installed' if j==0 else f'Astra   LOD{j-1}',17,sand)
    for k,(clip,phase,a) in enumerate([('Standing',0,0),('Walking',.23,180),('Attack',.40,-35),('Death',.69,112)]):
        i=pose_idx(model,clip,phase)
        hip=model.world(clip)[1]['B_Pelvis'][i,:3,3]
        center=hip+[0,.07,0] if k!=3 else hip+[0,.13,-.22]
        tile(im,model.draw(clip,i,a,(392,416),1.81 if k!=3 else 2.45,center,clay=False),x,99+418*k)
save(im,'coverage')

im=board(4*396,4*380+32,'440    /    Creases in the neck, cloth and greave    ·    front faces only',
         'Installed source then Astra LOD0, LOD1 and LOD2    /    front and underside views at the ray test angles')
for j,model in enumerate([models[0],m,Model(new,1),Model(new,2)]):
    x=396*j
    text(im,x+8,74,'Installed' if j==0 else f'Astra   LOD{j-1}',17,sand)
    for k,(clip,phase,bone,offset,elev) in enumerate([('Standing',.25,'B_Neck',[-.10,0,0],-25),
            ('Attack',.5,'B_Neck',[.08,0,0],-60),('Attack',.65,'B_Pelvis',[0,-.045,.22],15),
            ('Fidget',.2,'B_L_Foot',[0,.16,.03],60)]):
        i=pose_idx(model,clip,phase)
        center=model.world(clip)[1][bone][i,:3,3]+offset
        limb=np.char.startswith(model.owner,'B_L_') if k==3 else None
        tile(im,model.draw(clip,i,0,(394,378),.66,center,elev=elev,show=limb,exclude=True),x,102+k*380)
save(im,'creases')

levels=[m,*[Model(new,k) for k in range(1,4)]]
w=396
heights=[435,212,105]
im=board(w*6,sum(heights)*2+6*33,
    '440    /    Live switches    ·    960 px focal length    ·    view at 100%',
    'Front and back    /    Installed then adjacent Astra levels, rendered at the same distance. The captions give projected bounds and camera distance.')
y=72
with (OUT/'switches.csv').open('w') as stream:
    print('clip,instant_s,direction,levels,projected_px,diameter_m,camera_m,game_units',file=stream)
    for k,h in enumerate(heights):
        for direction,scale in [('Out',.9),('In',1.1)]:
            px=round([500,200,80][k]*scale)
            for column,(clip,phase,a) in enumerate([('Standing',0,0),('Walking',.31,180)]):
                i=pose_idx(m,clip,phase)
                center,d=bounds(m,clip,i)
                dist=d*(960/px+.5)
                assert abs(960*d/(dist-d/2)-px)<.001
                print(clip,m.world(clip)[0][i],direction,f'{k}/{k+1}',px,round(d,4),round(dist,4),round(dist*154.3123,1),sep=',',file=stream)
                for j,q in enumerate([models[0],levels[k],levels[k+1]]):
                    x=(column*3+j)*w
                    caption=f'{direction}   {px} px     ·     {dist:.2f} m     /     Installed' if j==0 else f'Astra   LOD{k+j-1}'
                    text(im,x+10,y+6,caption,16,sand if j else white)
                    tile(im,q.draw(clip,pose_idx(q,clip,phase),a,(w-2,h-2),w*dist/960,center,persp=dist),x,y+32)
            y+=h+33
save(im,'switches')

# Keep the rear edge of the harness in frame throughout the high draw.
w=386
h=344
im=board(6*w,6*h+82,'440    /    Profile    ·    Walking and Attack',
    'Installed    /    A2    /    S5    ·    camera tracks upper spine. Times in seconds, attack frame numbers at 30 Hz.')
for l,(clip,frames) in enumerate([('Walking',[0,5,10,14,20,25]),('Attack',[14,16,18,20,22,24])]):
    y=72+l*(3*h+41)
    for j,f in enumerate(frames):
        text(im,j*w+9,y+8,f'{clip}    {f}/30    ·    {f/30:.3f} s',18,sand)
        for k,q in enumerate([models[0],before,m]):
            t,W,_=q.world(clip)
            i=np.argmin(abs(t-f/30))
            center=W['B_Spine2'][i,:3,3]+[0,.045,.02]
            tile(im,q.draw(clip,i,90,(w-2,h-2),1.21,center),j*w,y+40+k*h)
save(im,'profile')
