"""G1 source joints on the left, fmp proportions on the right, with original joint directions."""
from inputs import *
from PIL import ImageDraw
from scipy.spatial import ConvexHull
models=[Model(Glb(path)) for path in paths]
ids=[[1,40,41,42,56,57,58,60,62,63,64,66,67,68,69,70,71,72],
     [89,22,15,14,20,18,17,17,12,10,9,9,6,5,4,2,1,0],
     [51,40,1,0,38,37,36,29,19,18,17,10,49,48,47,45,44,43]]
groups=[['Standing','stand1','RelaxIdle','Walk','Walking','RelaxWalkFemale','Female Walk'],
        ['run','Jog','RelaxRunForward','Running (5)','Look Behind Run','Hit','Wince1'],
        ['Fidget','Fidget3','Fidget4','RelaxTalk3','Conv1'],
        ['Die1','Die2','Death','Dead','RelaxFall']]
record={}
def unit(v):
    return v/np.linalg.norm(v)

for page,group in enumerate(groups,1):
    w=164 if page<4 else 222
    h=209
    scene=Image.new('RGB',(w*8,h*len(group)),'#242932')
    draw=ImageDraw.Draw(scene)
    for r,clip in enumerate(group):
        idx=next((i for i,m in enumerate(models) if clip in m.clips),3)
        if idx==3:
            data=np.load(work/(clip+'.npz'))
            times=np.arange(len(data['v']))/data['fps']
            parents=data['parents']
            def sample(t):return data['v'][np.argmin(abs(times-t))]
            ix=data['ids']
        else:
            m=models[idx]
            times=m.clip_times(clip)
            parents=m.parent
            ix=ids[idx]
            def sample(t):
                world=np.asarray(m.world(m.sample(clip,t)))
                v=world[:,[0,2,1],3]*[[1,-1,1],[1,-1,1],[-1,1,1]][idx]
                if idx==0:v[:,2]+=.94
                if idx==2:v*=.68
                return v
        dur=float(times[-1])
        def pose(v):
            p=v[ix].copy()
            if idx==1: # rigid hands, no finger joints
                for j in (7,11):p[j]+=.115*unit(p[j-1]-p[j-2])
            return p
        positions=np.stack([pose(sample(t)) for t in times])
        motions=positions-positions[:,:1]
        step=np.ptp(motions,axis=0)
        record[clip]=dict(source=paths[idx].name if idx<3 else clip+'.fbx',duration_s=dur,keys=len(times),
            shoulder_difference_mm=float(np.abs(positions[:,4,2]-positions[:,8,2]).max()*1000),
            wrist_excursion_mm=1000*step[[6,10]].max(),head_excursion_mm=1000*step[3].max(),
            min_mm=(motions.min(0)*1000).round(2).tolist(),max_mm=(motions.max(0)*1000).round(2).tolist())
        print(clip,'%.3fs'%dur,'shoulder delta %3.0f, wrist %4.0f, head %3.0f'%(record[clip]['shoulder_difference_mm'],step[[6,10]].max()*1000,step[3].max()*1000))
        for f,(az,t) in enumerate(zip([0,47,90,25],[.06,.32,.6,.98])):
            allpts=sample(t*dur)
            p=pose(allpts)
            for proxy in (0,1):
                q=p.copy()
                if proxy:
                    # Reconstruct a stick figure from source directions, retaining our actual limb lengths.
                    if idx==3:q[0,2]+=.20
                    q[1]=q[0]+.389*unit(p[1]-p[0])
                    q[2]=q[1]+.103*unit(p[2]-p[1])
                    q[3]=q[2]+.092*unit(p[3]-p[2])
                    for j,k,s in [(4,12,-1),(8,15,1)]:
                        q[j]=q[1]+.158*s*unit(p[8]-p[4])
                        q[k]=q[0]+.406*unit(p[k]-p[0])
                        for b,length in [(j+1,.26),(j+2,.247),(j+3,.09),(k+1,.40),(k+2,.15)]:
                            q[b]=q[b-1]+length*unit(p[b]-p[b-1])
                a=np.deg2rad(az)
                U=np.array([np.cos(a),np.sin(a),0])
                center=(q.max(0)+q.min(0))/2
                x=(f*2+proxy)*w
                y=r*h
                floor=y+h-(34 if page==4 else 17)
                def xy(v):return x+w/2+85*((v-center)@U),floor-85*v[2]
                draw.line((x,floor,x+w,floor),fill='#566171')
                def line(a,b,radius,tone):
                    draw.line([xy(a),xy(b)],tone,radius*2)
                    for v in (a,b):
                        i,j=xy(v)
                        draw.ellipse((i-radius,j-radius,i+radius,j+radius),fill=tone)
                if not proxy:
                    for i,j in enumerate(parents):
                        if j>=0 and (idx==3 or j in m.joints):line(allpts[j],allpts[i],1,'#667d87')
                else:
                    for k,s,col in [(12,-1,'#dc9c6a'),(15,1,'#99cbea')]:
                        line(q[0]+s*.081*unit(q[15]-q[12]),q[k],6,col)
                    line(q[4],q[8],6,'#adc0c5')
                    line(q[0],q[2],11,'#adc0c5')
                    line(q[3],q[3]+.078*unit(q[3]-q[2]),10,'#c7c0b9')
                    facing=np.cross(unit(q[8]-q[4]),unit(q[2]-q[0]))
                    line(q[3]+.025*unit(q[3]-q[2]),q[3]+.025*unit(q[3]-q[2])+.127*facing,2,'#c7c0b9')
                    hem=.03*q[0]+.97*(q[13]+q[16])/2
                    skirt=[xy(b+u*U) for b,z in [(hem,.35),(.65*q[0]+.35*hem,.196),(q[0],.176)] for u in (-z,z)]
                    draw.polygon([skirt[i] for i in ConvexHull(skirt).vertices],fill='#658183')
                for i,j in [(0,1),(1,2),(2,3),(1,4),(1,8),(0,12),(0,15)]:
                    if not proxy: line(q[i],q[j],2,'#d7e1e3')
                for j,k,color in [(4,12,'#dc9c6a'),(8,15,'#99cbea')]:
                    for i in [j,j+1,j+2,k,k+1]:
                        line(q[i],q[i+1],(5 if i==j else 3) if proxy else 2,color)
                    if proxy: line(q[j],q[j]+.3*(q[j+1]-q[j]),7,color)
                draw.text((x+4,y+1),f'{clip}  {dur*t:.2f} s' if not proxy else f'Astra   {az}°',fill='#f0e2ce')
    scene.save(P/f'review/G1_candidates_{page}.png')
(P/'review/G1.json').write_text(json.dumps(record,indent=2))
