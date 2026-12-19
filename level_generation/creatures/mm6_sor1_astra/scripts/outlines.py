"""Silhouette extrema on the seven paired garment loops at each baked half frame."""
from plates import *
def contours(role):
    G=load_clip(role)
    ids=np.column_stack([np.array(s['outer']),np.array(s['bands']).transpose(1,0,2).reshape(7,4)])
    q=np.stack([skinning(g,ids.ravel()).reshape(7,-1,3) for g in G])
    z=q[:,:,:,2].mean(2)
    lo=q[:,:,:,:2].min(2)
    hi=q[:,:,:,:2].max(2)
    stats=dict(samples=len(q))
    if role!='Dead':
        upright=np.ones(len(q),bool)
        if role=='Death':
            upright=np.array([anchor(g,'Pelvis')[2]>805 for g in G])
        edge=np.concatenate([hi,-lo],axis=2)[upright]
        slope=np.arctan2(np.diff(edge,axis=1),-np.diff(z[upright],axis=1)[:,:,None])
        bend=abs(np.degrees(np.diff(slope,axis=1)))[:,1:]
        gap=np.diff((hi-lo)[upright],axis=1)[:,3:]
        stats.update(upright=int(upright.sum()),max_turn_deg=bend.max((0,1)).round(2).tolist(),
                     min_width_change_mm=gap.min((0,1)).round(2).tolist())
    if role=='Attack':
        d=(hi+lo)[:,-1]*.5-np.array([anchor(g,'Pelvis')[:2] for g in G])
        stats['hem_from_start_mm']=(d[54]-d[0]).round(2).tolist()
    if role in ('Death','Dead'):
        stats['rim_z_mm']=np.round([q[-1,-1,:,2].min(),q[-1,-1,:,2].max()],2).tolist()
        g=G[-1]
        stats['head_low_mm']=round(float(skinning(g,np.arange(s['head']))[:,2].min()),2)
        b=g[index['Spine3'],:3,:3]
        stats['roll_deg']=round(float(np.degrees(np.arctan2(b[2,0],b[2,1]))),2)
    print(role,stats)
    return stats,q
if __name__=='__main__':
    data={}
    im=Image.new('RGB',(2020,5*614),(22,28,34))
    ink=ImageDraw.Draw(im)
    for i,role in enumerate(clips):
        stats,v=contours(role)
        data[role]=stats
        x,y=i%2*1010,i//2*614
        ink.text((x+32,y+9),f'{role}    /    {len(v)} samples',font=font(24,True),fill='#e8f4fa')
        # Union the projected quad faces. Tracing only visible boundaries keeps the raised hem.
        from PIL import ImageFilter
        scale=.40
        canvas=np.zeros((554,997,3),float)
        for k,rings in enumerate(v[:,:,:len(s['outer'][0])]):
            xy=((rings[:,:,1:]*[1,-1]+[1170,1290])*scale).astype(np.int32)
            f=np.stack([xy[:-1,:-1],xy[1:,:-1],xy[1:,1:],xy[:-1,1:]],2)
            mask=Image.new('L',(997,554))
            pen=ImageDraw.Draw(mask)
            for poly in f.reshape(-1,4,2):pen.polygon(poly.ravel().tolist(),255)
            edge=np.asarray(mask.filter(ImageFilter.FIND_EDGES))
            t=k/(len(v)-1)
            canvas[edge>0]+=np.array([.12+.84*t,.71,.99-.74*t])*1.9
        pic=Image.fromarray(np.uint8(24+220*(1-np.exp(-canvas*.52))))
        im.paste(pic,(x+6,y+48))
        ink.line((x+6,y+564,x+1003,y+564),fill='#567085')
    im.save(out/'side_outline.png')
    (out/'outlines.json').write_text(json.dumps(data,indent=2))
    for role,stats in data.items():
        if role!='Dead':
            assert max(stats['max_turn_deg'])<=35 and min(stats['min_width_change_mm'])>=-10,role
        if role in ('Death','Dead'):
            assert stats['rim_z_mm'][1]<=60 and 25<=stats['roll_deg']<=40
