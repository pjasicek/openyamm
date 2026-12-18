"""One pass over the frozen S4 paint. Work in bind coordinates, including the chart padding."""
from jaw import P,w,src,out,ease
from texels import sample
from scipy.spatial import cKDTree
import numpy as np,sys,json,colorsys
from PIL import Image
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,linear_to_srgb,LUMA
original=src/'textures'
tex=P/'textures'
def read(key):return np.array(Image.open(original/(key+'.png')),dtype='f')
def save(key,m):
    assert np.isfinite(m).all()
    Image.fromarray(m.round().clip(0,255).astype('uint8')).save(tex/(key+'.png'))
def head():
    a=np.load(src/'head_1024_samples.npz')
    label=np.load(src/'head_uv.npz')['tags'][a['face']]
    x,y,z=a['xyz'].transpose(2,0,1)
    side=abs(x)
    rgb=read('fmp_head_basecolor')
    spec=read('fmp_head_orm')
    # Resample the actual brow hairs, independently on each side, along the new arch.
    face=np.isin(label,['Face','Brow'])&(y<-72)
    band=face&(side>6)&(side<59)&(z>1524)&(z<1549)
    for sign in [1,-1]:
        m=band&(x*sign>0)
        s,b=side[m],z[m]
        old=np.interp(s,np.arange(12,55,3),[1533.8,1534.8,1536,1537,1538,1539,1540,1540.9,
                      1541.6,1542.1,1542,1541.5,1541,1539,1537])
        crest=np.interp(s,[12,21,30,37,42,48,54],[1539.5,1539.6,1540.1,1540.5,1540.2,1538.9,1536.4])
        thick=.64+.21*ease((s-14)/20)
        source_z=old+(b-crest)/thick
        sample=m&a['inside']
        tree=cKDTree(np.c_[side[sample],z[sample]])
        d,j=tree.query(np.c_[s,source_z],k=5)
        weights=np.exp(-(d/.41)**2)
        ink=np.einsum('ij,ijk->ik',weights,rgb[sample][j])/np.maximum(weights.sum(1,keepdims=True),1e-10)
        ink[:,:3]+=np.array([10,6,3])
        skin=np.array([223,157,113])
        strength=(.50+.41*ease((s-13)/16))*ease((s-10)/5)*ease((57-s)/7)
        strength*=ease((4.8-abs(b-crest))/2)*ease((1.2-d[:,0])/.75)
        paint=skin+(ink[:,:3]-skin)*strength[:,None]
        amount=ease((s-7)/4)*ease((58-s)/4)*ease((1548-b)/4)
        amount*=ease((b-np.interp(s,[12,19,29,43,54],[1525,1526,1531,1532,1530]))/3.5)
        # The fringe overlaps the far tail on her right temple.
        if sign<0:amount*=1-ease((s-42)/7)*ease((b-1538)/4)
        rgb[m,:3]+=(paint-rgb[m,:3])*amount[:,None]
    # Keep a softly occluded upper edge, with warm whites and a satin eye.
    eye=np.isin(label,['Eye','Iris','Pupil','Limbus'])
    sclera=(label=='Eye')|(label=='Limbus')
    rgb[sclera,:3]*=[.803,.761,.723]
    rgb[sclera,:3]*=(1-.163*ease((z[sclera]-1522.7)/3.3))[:,None]
    rgb[label=='Iris',:3]*=[1.03,1.0,.95]
    rgb[label=='Pupil',:3]*=[.81,.76,.69]
    spec[eye,:3]=[1,207,0]
    lip=label=='Lip'
    rgb[lip,:3]+=[6,5,-5]
    # Lift the downturned paint at the corner, keeping the lip mesh untouched.
    ends=np.isin(label,['Face','Lip'])&(side>12)&(side<29)&(y<-99)&(abs(z-1459)<6)
    for sign in [1,-1]:
        m=ends&(sign*x>0)
        s,h=side[m],z[m]
        weight=ease((s-12)/9)*ease((29-s)/6)*ease((6-abs(h-1459))/2)
        old=m&a['inside']
        d,j=cKDTree(np.c_[side[old],z[old]]).query(np.c_[s,h-weight*1.35],k=4)
        k=np.exp(-(d/.35)**2)
        col=np.einsum('ij,ijk->ik',k,rgb[old,:3][j])/k.sum(1,keepdims=True)
        rgb[m,:3]+=(col-rgb[m,:3]+np.array([12,10,7]))*weight[:,None]
    save('fmp_head_basecolor',rgb)
    save('fmp_head_orm',spec)
def body():
    tags=np.load(w/'body_uv.npz')['tags'][sample('body',2048)[0]]
    rgb=read('fmp_basecolor')
    rgb[np.isin(tags,['Bodice','Skirt','Lining','Hem']),:3]+=[28,14,4]
    rgb[np.isin(tags,['Sleeve','Blouse','Collar','Collar edge','Cuff','Cuff edge']),:3]+=[6,-8,-35]
    save('fmp_basecolor',rgb)
    ramps=json.loads((original/'fmp_ramps.json').read_text())
    for material in ramps['materials']:
        for tier in ['fmp_a','fmp_c']:
            ramp=material['ramps'][tier][0]
            stops=linear_to_srgb(np.array(ramp['colors']))
            if tier=='fmp_a':stops*=1.06
            else:
                hue=1-.842*(stops.max(1,keepdims=True)-stops)/np.ptp(stops,axis=1,keepdims=True)
                stops=hue*((stops@LUMA)*1.01/(hue@LUMA))[:,None]
            stops=stops.clip(0,1)
            assert np.all(np.diff(stops@LUMA)>0)
            ramp['colors']=srgb_to_linear(stops).round(7).tolist()
    assert ramps['materials'][0]['ramps']==ramps['materials'][1]['ramps']
    (tex/'fmp_ramps.json').write_text(json.dumps(ramps,indent=2)+'\n')
def predict():
    from brightness import patches
    old=json.loads((P/'review/s3b/brightness.json').read_text())['fmp']
    new=patches('fmp')
    game=dict(cheek=([166,163,139],[.39,.39,.38]),bodice=([69.2,59.5,51],[.24]*3),
              sleeve=([144.6,116.9,84.4],[.36,.36,.34]),apron=([139.2,138.5,113.7],[.10,.39,.46]))
    predictions={}
    for i,t in enumerate('ABC'):
        values=predictions[t]={}
        for label,(Y,S) in game.items():
            a,b=old[t][label],new[t][label]
            hue=colorsys.rgb_to_hsv(*b['rgb'])[0]*360
            values[label]=[round(Y[i]*b['Y']/a['Y'],2),round(S[i]*b['S']/a['S'],3),round(hue,2)]
        print(t,values)
    (out/'colour.json').write_text(json.dumps(dict(paint=new,game_Y_S_and_paint_hue=predictions),indent=2))
if __name__=='__main__':
    head()
    body()
    predict()
