from motion import *
import fast
def scene(r,p):
    j=names.index(weapon)
    return (np.vstack([skin(r,p),prop['v']@r[j].T+p[j]]),np.vstack([model['f'],prop['f']+len(model['v'])]),
        np.vstack([A([colors[m] for m in g['mats']])[g['mat']] for g in [model,prop]]))
if __name__=='__main__':
    data=np.load(P/'work/clips.npz')
    folder=P/'review/stop_a'
    folder.mkdir(exist_ok=True)
    path=folder/'auditions.png'
    if path.parent.is_dir():
        from PIL import Image,ImageDraw
        rows=[]
        for trial,label in [('w','LoMM'),('r','RPG'),(None,'A2')]:
            r,p,t=build('Attack',trial) if trial else [data['Attack|'+k] for k in ('R','p','s')]
            for az in (0,-90):
                row=[]
                for i in [8,15,19,21,24,28,33,41]:
                    v,f,col=scene(r[i],p[i])
                    axes=A(fast.view_axes(az,0))
                    q=v@axes.T
                    target=axes.T@((q.max(0)+q.min(0))*.5)
                    rgb=fast.draw(v,f,col,az,0,target,np.ptp(q,axis=0)[:2].max()*1.08,350)
                    im=Image.fromarray((rgb*255).astype('uint8'))
                    ImageDraw.Draw(im).text((3,4),label+' '+str(i),fill='white')
                    row.append(np.asarray(im)/255)
                rows.append(row)
        fast.save(rows,path)

