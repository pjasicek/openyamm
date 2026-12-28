"""Review from the GLBs. Sample actual skin and attachment at matching times, no frame files."""
from show import *
import sys
from PIL import Image,ImageDraw
def save(rows,path,captions=None):
    x=np.vstack([np.hstack(line) for line in rows])
    sheet=Image.fromarray((x.clip(0,1)*255).astype('uint8'))
    if captions:
        page=Image.new("RGB",(sheet.width,sheet.height+24),(49,51,54))
        page.paste(sheet,(0,24))
        pen=ImageDraw.Draw(page)
        for i,s in enumerate(captions):
            pen.text((8+i*sheet.width//len(captions),5),s,fill='#ffc233' if 'RELEASE' in s else '#ffffff')
        sheet=page
    sheet.save(r/path,quality=94)
def track(c,w,ts):
    tip=w['Crossbow']@np.array([0,.03078,.42174,1])
    paths=[tip[:,:3]*1000]+[w['B_'+s+'_Hand'][:,:3,3]*1000 for s in 'RL']
    cells=[]
    for az in (0,-90):
        v=sample(w,abs(ts-1.05).argmin() if c=='Attack' else 0)
        size=2120 if c in ('Dead','Death') else 1710
        center=[-139,590,-198] if c in ('Death','Dead') else [0,727,100]
        # Include the sideways sweep in Hit as well as the fall past the starting pose.
        size=max(size,2.14*np.abs(np.vstack([v,*paths])-center).max())
        im=draw(v,az,0,center,size,446,1,bg=(.15,.16,.17))*.7
        canvas=Image.fromarray((im*255).astype('uint8'));pen=ImageDraw.Draw(canvas)
        for q,col in zip(paths,['#ffc233','#66ebff','#ff737a']):
            p=(q-center)*446/size
            points=list(zip(223+p[:,0 if az==0 else 2],223-p[:,1]))
            pen.line(points,fill=col,width=1)
            for i,(x,y) in enumerate(points):
                k=5 if c=='Attack' and abs(ts[i]-1.05)<.001 else 1.65
                pen.ellipse((x-k,y-k,x+k,y+k),fill=col,outline='white' if k==5 else None)
        pen.text((10,10),c+'    '+('Front' if az==0 else 'Right'),fill='white')
        cells.append(np.asarray(canvas)/255.)
    return cells
def handmask(side,c):
    keep=np.isin(names,[part+side for part in ('Biceps','Bracer','Rim','Stud','Palm','Digit')])
    if side=='R' or c=='Attack':keep|=np.isin(names,('Quarrel','Point','String','Flight'))|(np.arange(len(names))>=len(V))
    if side=='L' and c=='Fidget':keep|=names=='Beard'
    return keep
def film(c):
    ts,w=g.world(c);end=ts[-1]
    times=np.linspace(0,end,8,endpoint=c not in ('Walking','Walk2','Running','Sprint','Standing'))
    if c=='Attack':times=[0,.22,.38,.49,.59,.67,.73,.85,1.0167,1.05,1.0833,1.1333,1.19,1.33,1.53,1.76]
    if c=='Death':times=[0,.19,.36,.53,.69,.83,1.11,1.5]
    if c!='Attack':
        # Interleave extra samples on a second sheet, especially at the landing and the beard stroke.
        extra={'Death':[.75,.91,1.00,1.25],'Fidget':[.82,1.18,1.47,1.72],'Hit':[.05,.13,.21,.32]}
        times=list(times)+extra.get(c,[(times[i]+times[i+1])/2 for i in (0,2,4,6)])
    ids=[int(np.argmin(abs(ts-t))) for t in times]
    assert len(set(ids))>=10
    vs=[sample(w,i) for i in ids]
    dead=c in ('Death','Dead')
    for j in range(0,len(ids),8):
        cells=[]
        for az in (0,-90):
            cells.append([draw(v,az,5,[-128,601,-375] if dead else [-205 if c=='Hit' else -62,740 if c=='Attack' else 707,107],2320 if dead else 1820 if c=='Hit' else 1680 if c=='Attack' else 1580,320,1) for v in vs[j:j+8]])
        for side in 'RL':
            for az in (48,-60) if side=='R' else (-38,64):
                row=[]
                for v,i in zip(vs[j:j+8],ids[j:j+8]):
                    ctr=w['B_'+side+'_Hand'][i,:3,3]*1000
                    row.append(draw(v,az,16,ctr,362,320,1,mask=handmask(side,c)))
                cells.append(row)
        labels=['%s   %.3f s'%(c,ts[i])+('   RELEASE' if c=='Attack' and abs(ts[i]-1.05)<.001 else '') for i in ids[j:j+8]]
        suffix='2' if c=='Attack' else 'Extra'
        save(cells,c+(suffix if j else '')+'.jpg',labels)
    if c=='Attack':
        rows=[]
        for az in (-90,-43,0,43,90):
            rows.append([draw(v,az,6,[-75,1000,158],1210,320,1) for v in vs[5:13]])
        save(rows,'shoulders.jpg')
        # Binding fits 1.05 seconds to 1.25 in play. Two game frames each side at 30 Hz.
        rows=[[],[]]
        for j in range(-2,3):
            f=(1.05+j/30*1.05/1.25)*60
            i=int(f)
            v=sample(w,i)*(1-f+i)+sample(w,i+1)*(f-i)
            rows[0].append(draw(v,0,0,[-54,1135,0],1470,364,2,persp=2390))
            rows[1].append(draw(v,-80,9,[-91,1040,393],1200,364,2))
        save(rows,'victim.jpg',['-2   /   1.183 s','-1   /   1.217 s','RELEASE   /   1.250 s','+1   /   1.283 s','+2   /   1.317 s'])
    if c in ('Standing','Walking','Walk2','Running','Sprint','Attack'):
        steps=[0,2,4,6,9,12,14,15] if c=='Attack' else range(8)
        keep=np.isin(names,'Apron Scales Mantle Belt BeltStud Ring Pin Buckle LegL LegR MailCuff Hauberk ShaftR ShaftL BootL BootR SoleL SoleR'.split())
        rows=[[draw(vs[j],az,2,[0,449,0],777,320,2,mask=keep) for j in steps] for az in (0,-90,180)]
        save(rows,'skirt'+c+'.jpg',['%.3f s'%ts[ids[j]] for j in steps])
    if c=='Fidget':
        ids=[int(np.argmin(abs(ts-t))) for t in [.71,.81,1.08,1.3,1.55,1.75,1.90]]
        rows=[[draw(sample(w,i),az,1,[30,867,216],588,320,2) for i in ids] for az in (11,-72,-100)]
        save(rows,'stroke.jpg',['%.3f s'%ts[i] for i in ids])
    return track(c,w,ts)
def looks():
    rows=[]
    for c,t in zip(clips,[0,.15,.38,.16,.23,1.05,.20,1.18]):
        if c in ('Death','Dead'):continue
        row=[]
        for y,pitch in corners:
            v,w=frame(c,t,(y,pitch))
            row.append(draw(v,y-8,6,[0,w['B_Head'][1]-33,w['B_Head'][2]],807,320,1))
        rows.append(row)
    save(rows[:4],'turn1.jpg');save(rows[4:],'turn2.jpg')
if __name__=='__main__':
    todo=sys.argv[1:] or clips
    traces=[film(c) for c in todo]
    if len(todo)==len(clips):
        save([traces[clips.index('Attack')]],'trajectory.png',['Yellow   muzzle       Cyan   right wrist       Red   left wrist','RELEASE   1.050 s   /   white rims'])
        for k in range(0,10,5):save(traces[k:k+5],f'paths{k//5+1}.jpg')
        looks()
