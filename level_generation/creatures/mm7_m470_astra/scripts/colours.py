"""Sample the displayed sprite board and the same full-height front view at each LOD."""
from boards import sprite
from levels import OUT, W, MODEL, use, points, pic, board, tier_board, Image, np

use(MODEL)
pose=points(0,'Standing',0)
height=pose[:,1].max()
sprite(pose,height)
tier_board()

# In the first row of sprite.png, coordinates from the top left of the whole board.
# The limb samples pool both sides, with the seam included and the rings outside.
patches={
    'trunk':[(518,307,605,371)],
    'thigh':[(497,410,535,470),(587,410,625,470)],
    'shin':[(490,548,506,644),(616,548,632,644)],
    'cuff':[(407,287,429,343),(693,287,715,343)]}
cells=[]
with (OUT/'colours.tsv').open('w') as stream:
    print('pass\tLOD\tpatch\tR\tG\tB\tR/G\tG/B\tSD_Y\tboxes_xyxy',file=stream)
    for rev,path,folder in [('B2',W/'before_b3'/MODEL.name,OUT.parent/'stopB2'),('B3',MODEL,OUT)]:
        use(path)
        for i in range(4):
            if i==0:
                im=Image.open(folder/'sprite.png').crop((374,24,748,744))
            else:
                im=pic(i,'Standing',0,0,0,0,[0,height/2,0],height*720/680,720).crop((173,0,547,720))
            cells.append((im,f'{rev}   LOD{i}'))
            for part,boxes in patches.items():
                samples=[np.asarray(im)[y-24:v-24,x-374:u-374].reshape(-1,3) for x,y,u,v in boxes]
                rgb=np.concatenate(samples)
                r,g,b=rgb.mean(0)
                spread=(rgb@[.299,.587,.114]).std()
                if rev=='B3':
                    if part=='cuff':
                        assert np.allclose([r,g,b],[45,28,21],atol=2), (i,r,g,b)
                    else:
                        assert 1.36<=r/g<=1.47 and 1.20<=g/b<=1.35,(i,part,r/g,g/b)
                print(rev,i,part,*np.round([r,g,b,r/g,g/b,spread],4),boxes,sep='\t',file=stream)
board('colour_levels',cells,4)
