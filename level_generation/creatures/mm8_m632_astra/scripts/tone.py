"""Sample the middle dwarf at the same camera. Rectangles exclude horns, studs and shoulder thorns."""
from native import sprite, np, Image, P
import sys, json
# Left and right are those of the viewer, in the unscaled PNG. Right and bottom exclusive.
game = dict(crown=[(767,297,833,327)], sun=[(770,298,792,320)],
            plates=[(686,393,735,426),(865,393,914,426)], boot=[(860,658,896,687)])
native = dict(crown=[(88,13,110,23)], sun=[(100,14,109,22)],
              plates=[(62,45,79,56),(116,45,132,56)], boot=[(117,151,131,162)])
def samples(im, rects,dy=0):
    out=[]
    for key,boxes in rects.items():
        patches=[np.asarray(im.crop((x,y+dy,u,v+dy))) for x,y,u,v in boxes]
        pixels=np.vstack([q.reshape(-1,q.shape[-1]) for q in patches])
        if pixels.shape[1]==4:
            assert np.count_nonzero(pixels[:,3])>=.98*len(pixels)
            pixels=pixels[pixels[:,3]>0]
        luma=pixels[:,:3]@[.2126,.7152,.0722]
        out.append(np.percentile(luma,[5,50,95,100]))
    return np.array(out)
d=P/'review'
baseline=d/'b/tone_b2.json'
old='--baseline' in sys.argv
if old:
    assert not baseline.exists()
    ids=['sa0','group','shade','dungeon','far1','shade1','dungeon1']
    b2={}
else:
    b2=json.loads(baseline.read_text())
    ids=list(b2)
print('sa0 with ACT 634',native,'day / shade',game,'dungeon y -40')
for name in ids:
    if name=='sa0':
        im=sprite('sa0',1)
        print('native dimensions',im.size)
        values=samples(im,native)
    else:
        with Image.open(d/'ingame'/name/'01-close.png') as im:
            assert im.size==(1600,900)
            values=samples(im,game,-40 if name.startswith('dungeon') else 0)
    if old:b2[name]=values.tolist()
    for part,b,c in zip(game,b2[name],values):
        print(name,part,'B2',np.round(b,1),'C',np.round(c,1),'median change %',round(100*(c[1]/b[1]-1),2))
if old:baseline.write_text(json.dumps(b2,indent=2)+'\n')
