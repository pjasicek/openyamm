"""Side-by-side GLB readback. The turn cameras track the pivot but retain live pitch."""
from textured import view,basis,image,tt,sheet,Image,Glb,np,json
from check7 import points,turns,palette,conv,old,target,review
from PIL import ImageOps
from functools import lru_cache

versions=[('S6',Glb(old)),('S7',Glb(target))]
final=versions[1][1]

@lru_cache(None)
def artwork(g,level,look):
    maps,ramps=[],[]
    for p in g.json['meshes'][level]['primitives']:
        j=p['extensions']['KHR_materials_variants']['mappings'][look]['material']
        mat=g.json['materials'][j]
        e=mat['extras']
        maps.append([image(g,mat['pbrMetallicRoughness']['baseColorTexture']),image(g,e['openyamm_region_mask'])])
        ramps.append(e['openyamm_region_ramps'])
    return maps,ramps

def camera(g,angle,at,s,w,h,dist=0,turn=None,level=0):
    b=basis(angle)
    v,t,n,st,groups=[],[],[],[],[]
    for i,pr in enumerate(g.json['meshes'][level]['primitives']):
        p,f,d=points(g,pr,turn)
        uv=g.accessor(pr['attributes']['TEXCOORD_0'])
        a,c,e=p[f].transpose(1,0,2)
        f=f[np.cross(c-a,e-a)@b[2]<0]
        t.extend(f+len(v))
        v.extend(p)
        n.extend(d[f])
        st.extend(uv[f])
        groups.extend([i]*len(f))
    return view(np.asarray(v),np.asarray(t),np.asarray(n),b,at,s,w,h,dist,np.asarray(st),np.asarray(groups))

def balance():
    views=[]
    report={}
    for name,g in versions:
        img=camera(g,0,[0,-25,1615],2.65,550,654)(*artwork(g,0,0),flat=True)
        for side in (0,1,2):
            tile=img.copy()
            if side!=1:
                x=275 if side==0 else 0
                tile.paste(ImageOps.mirror(img).crop((x,0,x+275,654)),(x,0))
            views.append((name+'   /   flat   /   '+['viewer left mirrored','original','viewer right mirrored'][side],tile))
        y,x=np.mgrid[:654,:275]
        x=275-x-.5
        lum=np.asarray(img)@tt.LUMA
        for region,l,r,u,d in [('brow',42,135,222,256),('orbit',43,117,255,324),('nose',2,45,359,399),
                                ('upper_lip',8,60,416,450),('cheek',54,112,330,401),('jaw',65,113,416,459)]:
            m=(x>=l)&(x<=r)&(y>=u)&(y<=d)
            left,right=lum[:,:275][m].mean(),lum[:,::-1][:,:275][m].mean()
            report.setdefault(region,{})[name]=np.round([left,right,abs(right-left)],2).tolist()
    sheet('s7/face_symmetry',3,views)
    print(report,flush=True)
    (review/'luma.json').write_text(json.dumps(report,indent=2)+'\n')
    for region,r in report.items():
        assert r['S7'][2]<max(2,.45*r['S6'][2]),region

def ears():
    views=[]
    for angle in [40,-40,90,-90]:
        for label,g in versions:
            cam=camera(g,angle,[np.sign(angle)*53,24,1590],3.7,366,310,660)
            views.append((f'{label}    /    {angle}°    /    A1',cam(*artwork(g,0,0))))
            if g is final:
                for look,letter in [(3,'B1'),(4,'B2')]:
                    views.append((f'S7    /    {angle}°    /    {letter}',cam(*artwork(g,0,look))))
    sheet('s7/ears',4,views)

def looks():
    views=[]
    for yaw,pitch in turns:
        cam=camera(final,0,[0,-12,1602],1.22,380,348,900,(yaw,pitch))
        views.append((f'S7    /    yaw {yaw}°    pitch {pitch}°',cam(*artwork(final,0,0))))
    sheet('s7/turns',3,views)
    for angle,name in [(40,'turned_ears'),(90,'turned_profile')]:
        views=[]
        for yaw in (-45,45):
            for pitch in (-25,0,25):
                for side in (1,-1):
                    turn=(yaw,pitch)
                    at=palette(final,turn)[5]@np.r_[conv.T@[53*side,26,1588],1000.]
                    cam=camera(final,yaw+side*angle,conv@at[:3],3.45,312,300,660,turn)
                    label=f'{yaw}° yaw   {pitch}° pitch   /   {side*angle}°'
                    views.append((label,cam(*artwork(final,0,4 if pitch==0 else 3))))
        sheet('s7/'+name,4,views)

def distance():
    views=[]
    for angle,look in [(0,0),(40,4),(-40,3)]:
        for i in range(4):
            cam=camera(final,angle,[0,9,1594],1.25,290,295,900,level=i)
            views.append((f'S7    /    LOD{i}    /    {angle}°',cam(*artwork(final,i,look))))
    sheet('s7/levels',4,views)

if __name__=='__main__':
    balance()
    ears()
    looks()
    distance()
