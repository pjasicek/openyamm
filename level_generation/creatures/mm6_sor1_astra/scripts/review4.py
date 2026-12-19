"""Sample the shipped node and its carried asset at each LOD in the same daylight."""
import review3 as page
from daylight import *
from scipy.spatial import cKDTree
out=P/'review/s4'
page.review=out
body=Glb(work/'reduced.glb' if 'probe' in sys.argv else P/'export/mm6_sor1_astra.glb')
staff4=Glb(P/'export/mm6_sor1_staff_astra.glb')
m=Model(body)
pole=next(i for i,node in enumerate(body.json['nodes']) if node['name']=='B_Staff')
@functools.lru_cache(maxsize=32)
def texture(glb,k):
    mat=glb.json['materials'][k]
    info=mat['extras']
    return (read(glb,mat['pbrMetallicRoughness']['baseColorTexture']),
            read(glb,info['openyamm_region_mask']),info['openyamm_region_ramps'],read(glb,mat['normalTexture']))
@functools.lru_cache(maxsize=8)
def meshes(glb,level):
    batches=[]
    for p in glb.json['meshes'][level]['primitives']:
        attrs={k:glb.accessor(v) for k,v in p['attributes'].items()}
        t=glb.accessor(p['indices']).astype(int).reshape(-1,3)
        mats=[next(row['material'] for row in p['extensions'][ext]['mappings'] if i in row['variants']) for i in range(3)]
        batches.append((attrs,t,mats))
    return batches
def posed4(world,level,tier=2):
    palette=world[m.joints]@m.inverse_binds
    for glb in (body,staff4):
        for a,t,materials in meshes(glb,level):
            if glb is body:
                mat=np.einsum('nk,nkij->nij',a['WEIGHTS_0'],palette[a['JOINTS_0'].astype(int)])
                v=np.einsum('nij,nj->ni',mat[:,:3],np.c_[a['POSITION'],np.ones(len(mat))])
                n=np.einsum('nij,nj->ni',mat[:,:3,:3],a['NORMAL'])
            else:
                v=apply(world[pole],a['POSITION'])
                n=a['NORMAL']@world[pole,:3,:3].T
            yield v[t]@C.T*1000,n[t]@C.T,a['TEXCOORD_0'][t],np.zeros(len(t),int),texture(glb,materials[tier])
def compare():
    from PIL import ImageDraw
    # Compare both sides of each switch using one projected actor height per row.
    views=[('Standing',0,0),('Walking',.2,38),('Attack',.75,-20),('Dead',0,20)]
    for level,size in enumerate((450,180,72),1):
        pics=[]
        for role,time,angle in views:
            world=m.world(m.sample(role,time))
            points=np.vstack([q[0].reshape(-1,3) for q in posed4(world,0)])
            ctr=(points.min(0)+points.max(0))/2
            tilt=31 if role=='Dead' else 0
            w,h=round(size*1.35),round(size*1.31)
            for k in (level-1,level):
                im=render3(posed4(world,k),angle,(w,h),1700*h/size,ctr,tilt=tilt,ss=3)
                if size<180:im=ImageOps.expand(im,(38,0,38,0),fill=page.bg)
                pics.append((role+'  ·  LOD '+str(k),im))
        page.board(f'switch_{size}',f'{size} px    /    LOD {level-1} → {level}',pics,2 if size==450 else 4)
    pics=[]
    pose=m.world(m.sample('Standing',0))
    for k,name in enumerate(['Sorcerer','Magician','Warlock']):
        for batch,label in [(old('sor1',k),'Previous'),(posed4(pose,0,k),'Astra')]:
            pics.append((name+'   /   '+label,render3(batch,0,(349,515),1940,(-45,0,870),ss=2)))
        sprite=Image.open(P.parent/f'mm6_sor1/native_variants/sor1sta0_{819+k}.png').convert('RGBA')
        tile=Image.new('RGB',(349,515),(48,55,64))
        sprite=ImageOps.contain(sprite.crop(sprite.getbbox()),(330,490),Image.Resampling.NEAREST)
        tile.paste(sprite,((349-sprite.width)//2,489-sprite.height),sprite)
        pics.append((f'Palette   /   {819+k}',tile))
    page.board('tiers','MM6     /     Shared light and scale     ·     attached staff',pics,3)
def wings():
    for role,k in [('Strike',20),('Attack',35),('Cast',53)]:
        g=load_clip(role)[k]
        world=m.world(m.sample(role,k/60))
        pics=[]
        for side,sign in [('L',1),('R',-1)]:
            center=anchor(g,side+' UpperArm')+g[index['Spine3'],:3,:3]@[sign*16,0,60]
            for angle,label in [(0,'Front'),(sign*90,'Side'),(180,'Back')]:
                im=render3(posed4(world,0),angle,(431,426),367,center,ss=2)
                pics.append((side+'   /   '+label,im))
        page.board('wings_'+role,f'CRESTS     /     {role} at {k/60:.3f} s     ·     front, side and back',pics,3)
if __name__=='__main__':
    import shutil
    for key in ['head_06','head_07','head_08','head_09','head_10','head_distance','lineup','hands','staff','trim','raw_final']:
        shutil.copyfile(review/(key+'.png'),out/(key+'.png'))
    wings()
    compare()
