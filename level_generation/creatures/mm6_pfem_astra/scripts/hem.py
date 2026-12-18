"""Eye-level occlusion of the hidden calf cuts and lining. Depth tested at 2x."""
from clay import *
import json,sys
def inspect(q,angle,distance,show=False):
    w,h=900,540
    im,project=render(q,angle,w,h,center=(0,.35,.13),distance=distance,span=1.29)
    tag=surface['tag']
    V=surface['v']
    labels=np.arange(len(tag))+1
    # Perspective-correct depth. drawClay tests nearest and rejects back faces.
    pts=project(q)[tri]
    pts[:,:,:2]*=2
    pts[:,:,2]=1-1/pts[:,:,2]
    packed=np.ascontiguousarray(np.dstack((pts,np.broadcast_to(labels[:,None],tri.shape))),np.float32)
    ids=np.zeros((h*2,w*2),np.float32)
    depth=np.ones_like(ids)
    clay(2*w,2*h,ids.ctypes.data,depth.ctypes.data,len(tri),packed.ctypes.data)
    seen,n=np.unique(ids[ids>0].astype(int)-1,return_counts=True)
    mask=tag[seen]=='Lining'
    cut=(tag[seen]=='Calf')&(V[tri[seen],2].max(1)>.27)
    if show:
        rgb=np.array(im)
        rgb[np.isin(ids[::2,::2],seen[mask]+1)]=[225,70,30]
        Image.fromarray(rgb).save(P/f'work/test{angle}.png')
        if mask.any():
            a=V[tri[seen[mask]]].mean(1)
            print(angle,a.min(0),a.max(0),a[a[:,2].argmax()])
    return im,dict(distance_m=distance,angle=angle,lining_pixels=int(n[mask].sum()),cut_pixels=int(n[cut].sum()))
if __name__=='__main__':
    q=np.load(P/'work/Dead.npy')[0]
    all_views=[]
    for angle in [0,-40,40]:
        row=Image.new('RGB',(1800,1080),'#22262c')
        for i,distance in enumerate((3,4,5)):
            im,result=inspect(q,angle,distance,len(sys.argv)>1 and i==2)
            all_views.append(result)
            row.paste(im,[(0,0),(900,0),(450,540)][i])
        if len(sys.argv)==1: row.save(folder/f'Dead_{angle}_3_4_5m.png')
    print(all_views)
    if len(sys.argv)==1:
        (folder/'hem.json').write_text(json.dumps(all_views,indent=2))
        assert not any(v['lining_pixels'] or v['cut_pixels'] for v in all_views)
