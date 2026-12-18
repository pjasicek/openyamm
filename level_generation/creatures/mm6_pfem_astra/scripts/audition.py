"""G1. Show candidate joints on the original skeleton and fitting volumes on Astra's proportions."""
from source import *
from PIL import Image,ImageDraw
from scipy.spatial import ConvexHull
relax=Model(Glb(P.parents[2]/'anim_library/humanoid_set/Relax.glb'))
mm=[1,40,41,42,56,57,58,60,62,63,64,66,67,68,69,70,71,72]
hum=[51,40,1,0,38,37,36,35,19,18,17,16,49,48,47,45,44,43]
groups=[['stand1','RelaxIdle','Walk','RelaxWalkFemale','RelaxWalkFemale2','run'],
        ['Fidget3','Fidget4','Conv1','Conv2','RelaxTalk3','Yawn'],
        ['Wince1','Wince2','cowerstart','Die1','Die2','RelaxFall']]
def unit(v):
    return v/np.linalg.norm(v)

for page,group in enumerate(groups,1):
    w=191 if page<3 else 242
    h=209
    scene=Image.new('RGB',(w*8,h*6),'#242932')
    draw=ImageDraw.Draw(scene)
    for r,clip in enumerate(group):
        isMM=clip in source.clips
        m=source if isMM else relax
        dur=float(m.clip_times(clip)[-1])
        for f,(az,t) in enumerate(zip([0,47,90,25],[.06,.32,.6,.93])):
            world=np.asarray(m.world(m.sample(clip,t*dur)))
            allpts=world[:,[0,2,1],3]*([1,-1,1] if isMM else [-1,1,1])
            if isMM: allpts[:,2]+=.94
            else: allpts*=.67
            p=allpts[mm if isMM else hum]
            for proxy in (0,1):
                q=p.copy()
                if proxy:
                    # Reconstruct a stick figure from source directions, retaining our actual limb lengths.
                    q[1]=q[0]+.31*unit(p[1]-p[0])
                    q[2]=q[1]+.135*unit(p[2]-p[1])
                    q[3]=q[2]+.095*unit(p[3]-p[2])
                    for j,k,s in [(4,12,-1),(8,15,1)]:
                        q[j]=q[1]+.161*unit(p[j]-p[1])
                        q[k]=q[0]+.44*unit(p[k]-p[0])
                        for b,length in [(j+1,.219),(j+2,.225),(j+3,.158),(k+1,.415),(k+2,.15)]:
                            q[b]=q[b-1]+length*unit(p[b]-p[b-1])
                a=np.deg2rad(az)
                U=np.array([np.cos(a),np.sin(a),0])
                D=np.array([np.sin(a),-np.cos(a),0])
                center=(q.max(0)+q.min(0))/2
                x=(f*2+proxy)*w
                y=r*h
                lift=18 if page==3 else 0
                def xy(v): return x+w/2+96*((v-center)@U),y+h-9-lift-(87 if lift else 96)*v[2]
                draw.line((x,y+h-9-lift,x+w,y+h-9-lift),fill='#566171')
                def line(a,b,radius,tone):
                    draw.line([xy(a),xy(b)],tone,radius*2)
                    for v in (a,b):
                        i,j=xy(v)
                        draw.ellipse((i-radius,j-radius,i+radius,j+radius),fill=tone)
                if not proxy:
                    for i in m.order:
                        if m.parent[i]<0 or i in ([1] if isMM else [51,52]): continue
                        line(allpts[m.parent[i]],allpts[i],1,'#667d87')
                else:
                    line(q[0],q[2],11,'#adc0c5')
                    line(q[3],q[3]+.078*unit(q[3]-q[2]),10,'#c7c0b9')
                    hem=(q[13]+q[16])/2
                    skirt=[xy(b+u*U) for b,z in [(hem,.38),(.65*q[0]+.35*hem,.27),(q[0],.18)] for u in (-z,z)]
                    draw.polygon([skirt[i] for i in ConvexHull(skirt).vertices],fill='#658183')
                for i,j in [(0,1),(1,2),(2,3),(1,4),(1,8),(0,12),(0,15)]:
                    if not proxy: line(q[i],q[j],2,'#d7e1e3')
                for j,k,color in [(4,12,'#dc9c6a'),(8,15,'#99cbea')]:
                    for i in [j,j+1,j+2,k,k+1]:
                        line(q[i],q[i+1],(5 if i==j else 3) if proxy else 2,color)
                    if proxy: line(q[j],q[j]+.3*(q[j+1]-q[j]),7,color)
                draw.text((x+4,y+1),f'{clip}  {dur*t:.2f} s' if not proxy else f'Astra   {az}°',fill='#f0e2ce')
    scene.save(P/f'review/G1_candidates_{page}.png')
