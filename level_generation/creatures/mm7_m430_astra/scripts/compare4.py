"""Compare calibrated poses and adjacent levels. Candidate and old attack use each weapon's own clip."""
import pose as p
from pose import G,C,P,B,np,Image
from boards import cap,sprite,tile
from surface_view import load_mesh,draw
assert p.final
live=P.parents[2]/'assets_source/worlds/mm7/models'
old=(G('',live/'mm7_m430.glb'),G('',live/'mm7_m430_dagger.glb'))
new=(p.body,p.knife)
def frame(models,clip,level,phase):
    g,k=models
    time,w=g.world(clip)
    i=round((len(time)-1)*phase)
    sk=g.j['skins'][0]
    ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    mat=np.stack([w[g.n[j]['name']][i] for j in sk['joints']])@ib
    v=[]
    for src in models:
        for pr in src.j['meshes'][level]['primitives']:
            a=pr['attributes']
            x=src.acc(a['POSITION']);x=np.c_[x,np.ones(len(x))]
            if src is g:x=np.einsum('nk,nkij,nj->ni',g.acc(a['WEIGHTS_0']),mat[g.acc(a['JOINTS_0'])],x)
            else:x=x@w['Dagger'][i].T
            v.append(x[:,:3]@C.T)
    return np.vstack(v)
def difference(a,b):
    one,two=np.asarray(a).astype('i'),np.asarray(b).astype('i')
    mask1,mask2=[(z!=[89,95,103]).any(2) for z in [one,two]]
    delta=abs(one-two).mean(2)[mask1|mask2]
    return np.array([delta.mean(),np.percentile(delta,99),(mask1&mask2).sum()/len(delta)])
def compare():
    for models in [old,new]:
        print('tris',[[sum(g.j['accessors'][t['indices']]['count']//3 for t in m['primitives']) for m in g.j['meshes']] for g in models])
    # Select the widest side view for each strike, so it includes the reach of the blade.
    phases=[]
    for m in [old,new]:
        n=len(m[0].world('Attack')[0])
        spans=[np.ptp(frame(m,'Attack',0,k/(n-1))[:,1]) for k in range(n)]
        phases.append(np.argmax(spans)/(n-1))
        print('widest Attack',np.argmax(spans),'of',n,max(spans))
    meshes=[[load_mesh(*models,l) for l in range(4)] for models in [old,new]]
    shots=[('Standing',0,0),('Standing',-90,0),('Standing',180,0),('Attack',-90,0),
           ('Walking',0,.28),('Running',-58,.45),('Death',-90,.50),('Dead',42,0)]
    levels=[[],[],[],[]]
    switch=[];far=[];native=[]
    for j,(clip,angle,phase) in enumerate(shots+ [('Standing',-45,0),('Standing',-135,0)]):
        tier=j%3 if j<8 else 0
        xs=[[frame(m,clip,l,phases[i] if clip=='Attack' else phase) for l in range(4)] for i,m in enumerate([old,new])]
        v=np.vstack((xs[0][0],xs[1][0]))
        tilt=40 if clip=='Dead' else 0
        r,u,d=p.fast.view_axes(angle,tilt)
        uv=v@np.stack([r,u],1)
        at=np.stack([r,u],1)@((uv.min(0)+uv.max(0))/2)
        span=np.ptp(uv,axis=0).max()*1.04
        def pic(i,l,h,t=tier):return draw(meshes[i][l],xs[i][l],angle,tilt,at,span,h,ss=2 if h<=550 else 1,tier=t)
        if clip=='Standing':
            a,b=[pic(i,0,524,0) for i in [0,1]]
            source=sprite([0,-45,-90,-135,180].index(angle),500)
            pad=Image.new('RGB',(354,524),'#595f67');pad.paste(source,((354-source.width)//2,12))
            native.append([cap(img,f'{label}   {angle}°') for label,img in zip(['Native','Installed','Candidate'],[pad,a.crop((85,0,439,524)),b.crop((85,0,439,524))])])
        if j>=8:continue
        far.append([cap(pic(1,l,410),f'LOD{l}    {clip}    {angle}°    {111+tier}') for l in range(4)])
        for l,h in enumerate([700,825,330,132] if clip=='Dead' else [700,550,220,88]):
            a,b=[pic(i,l,h) for i in [0,1]]
            if l:
                prev=[pic(i,l-1,h) for i in [0,1]]
                baseline=difference(prev[0],a);step=difference(prev[1],b)
                print(l,clip,angle,h,'old/new',difference(a,b).round(4),'old step',baseline.round(4),'new step',step.round(4),flush=True)
                if j==0:
                    row=[]
                    for z in [l-1,l]:
                        snap=pic(1,z,[0,500,200,80][l])
                        pad=Image.new('RGB',(snap.width,500),'#1b222b')
                        pad.paste(snap,(0,(500-snap.height)//2))
                        row.append(cap(pad,f'L{z}',h=29))
                        row.append(cap(snap.resize((500,500),Image.Resampling.NEAREST),f'LOD{z}    {snap.height} px',h=29))
                    switch.append(row)
            else:print(0,clip,angle,h,'old/new',difference(a,b).round(4))
            if j<4:
                row=[]
                for image,label in [(a,'Old'),(b,'S5')]:
                    row.append(cap(image,label,h=25))
                if l:
                    for image,label in [(a,'Old'),(b,'S5')]:
                        row.append(cap(image.resize((h*3,h*3),Image.Resampling.NEAREST),f'{label}   {clip}   {angle}°   {h}px ×3',h=19))
                levels[l].append(row)
    tile([native[0]+native[3],native[1]+native[4],native[2]],'sprite')
    tile(switch,'switch')
    tile(far,'levels')
    for l,rows in enumerate(levels):tile(rows,f'compare_lod{l}')
if __name__=='__main__':compare()
