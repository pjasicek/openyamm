"""Measure the projection before grading, compare under game light, and inspect shadow silhouettes."""
from bake import *
import view
from scipy.ndimage import grey_closing
saved=view.texture
maps={}
for name in ['Head','Body','Arm']:
    size,y,x,p,N,col,label,uv,fm,idx=pixels(name)
    w=np.load(W/'s4'/(name+'_samples.npz'))['confidence']
    print(name,len(w),'under .35',round(100*np.mean(w<.35),2),'%','under .003',round(100*np.mean(w<.003),2),'%')
    result=np.zeros((size,size,3),'f')
    result[y,x]=np.where((w<.35)[:,None],[.95,.08,.04],[.28,.47,.52])
    maps[name]=result[gutter(size,y,x)]
    if name!='Arm':
        mask=np.asarray(Image.open(P/'textures'/(name+'_Mask.png')))
        print('Red coverage above half',round((mask>127).mean()*100,2),'%')
    if name=='Head':
        raw=np.load(W/'s4/Head_samples.npz')['color']
        grade=np.asarray(Image.open(P/'textures/Head_Base.png'))[y,x]
        chosen=(w>.35)&(label=='Skull')&(p[:,1]<-.056)&(p[:,2]>1.536)
        for key,rgb in [('raw',raw),('grade',grade)]:
            luma=rgb@[.2126,.7152,.0722]
            L=np.zeros((size,size));L[y,x]=luma
            blur=gaussian_filter(L[gutter(size,y,x)],2)
            print('Face',key,'visible px',chosen.sum(),'mean fine detail',round(np.abs(luma-blur[y,x])[chosen].mean(),2))
def coverage(model,i,tier):return maps[model.j['materials'][i]['name'].split('_')[0]]
im=Image.new('RGB',(480*5,2*610+42),bg)
for j,(label,i,az,el) in enumerate([('Standing',0,0,0),('Standing',0,-95,0),('Standing',0,180,0),('Standing',0,51,48),('Attack',14,22,-18)]):
    m=pose(label,i)
    center=(m[0].max(0)+m[0].min(0))*.5
    for k in range(2):
        view.texture=coverage if k==0 else saved
        im.paste(render(m,az,el,center,2.4 if i else 1.94,606,480,aa=2),(480*j,38+610*k))
draw(im,15,7,'Raw projection  /  red below 0.35      •      final surface below      •      elevated three-quarter and underside of raised arm at right',18,gold)
im.save(D/'weak.jpg',quality=96)
for j in range(4):
    texname=['game/lod0','game/lod1','game/lod2','game/lod3'][j]
    shot=Image.open(D/texname/'01-close.png')
    if j==0:
        ref=Image.open(P/'review/ingame/before/01-close.png')
        frameset=[('previous',ref),('LOD0',shot)]
    else:frameset=[('LOD'+str(j),shot)]
    for key,frame in frameset:
        rgb=np.asarray(frame.convert('RGB').resize((1200,675)),float)
        for tier,u in zip('ABC',[950,600,250]):
            data=[]
            for dx,cy,r in [(8,286,4),(0,309,6),(0,263,4),(-25,480,13)]:
                q=rgb[cy-r:cy+r,u+dx-r:u+dx+r]
                lum=(q@[.2126,.7152,.0722]).mean()
                sat=(np.ptp(q,axis=2)/np.maximum(q.max(2),1)).mean()
                data.append(f'{lum:.1f}/{sat*100:.0f}')
            print(key,tier,'cheek neck band thigh, Y/S%',*data)
im=Image.new('RGB',(5*372,3*410),bg)
for l in range(5):
    q=g.j['meshes'][l+3]['primitives'][0] if l else None
    for j,(clip,i) in enumerate([('Standing',0),('Attack',14),('Death',26)]):
        if q:
            attr={k:g.acc(a) for k,a in q['attributes'].items()}
            F=g.acc(q['indices']).reshape(-1,3).astype('i')
            m=frames(clip)[1];M=np.stack([m[k][i] for k in bone])@ib
            skin=np.einsum('ij,ijkl->ikl',attr['WEIGHTS_0'],M[attr['JOINTS_0']])
            v=((skin[:,:3,:3]@attr['POSITION'][:,:,None])[:,:,0]+skin[:,:3,3])@C.T
        else:v=pose(clip,i)[0];F=tri[:len(f)]
        im.paste(render((v,v*0),-35,12,(0,.24,.45) if j==2 else (0,0,1.02),2.43,378,372,mode='stone',aa=2,faces=F),(l*372,j*410+29))
        draw(im,l*372+12,j*410+4,f'{clip}    /    '+(f'Shadow {l-1}' if l else 'Colour mesh 0'),16,gold)
im.save(D/'shadows.jpg',quality=95)

print("Tier C. Mean luma of 13 px patches, front left trouser, same 1600 x 900 camera.")
for place in ['day','dungeon']:
    for version in ['stopB','stopB2']:
        path=P/'review'/version/'game'/place/'01-close.png'
        shot=np.asarray(Image.open(path).convert('RGB')).astype('f')
        assert shot.shape==(900,1600,3)
        luma=shot@[.2126,.7152,.0722]
        patches=[(384,617),(384,694),(411,820),(466,821)]
        print(place,version,'thigh knee hem ground',*[round(luma[y-6:y+7,x-6:x+7].mean(),2) for x,y in patches])
