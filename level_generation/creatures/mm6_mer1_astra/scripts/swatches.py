"""Paired pixel boxes in the saved, directly rendered boards. Origins at top left."""
from parts import *
from PIL import Image
# Each pair gives a GLB box followed by the corresponding sprite patch.
boxes={
 'Face':((487,90,536,142),(139,86,194,135)),
 'Eye area':((490,94,533,104),(146,90,188,100)),
 'Chin':((494,126,528,141),(148,124,186,139)),
 'Right hand':((374,340,396,377),(31,334,55,383)),
 'Left hand':((626,340,648,377),(277,337,302,386)),
 'Both hands':(((374,340,396,377),(626,340,648,377)),((31,334,55,383),(277,337,302,386))),
 'Boot':((451,541,480,626),(103,541,134,627)),
 'Green':((452,183,569,293),(110,178,225,293)),
 'Trim hem':((430,512,588,535),(82,513,241,536)),
 'Cuff':((371,322,396,334),(33,319,51,329)),
 'Armhole':((427,186,435,205),(87,184,94,196)),
 'Neckline':((484,162,537,169),(148,158,181,165)),
 'Club head':((397,450,417,482),(55,450,77,478)),
 'Shaft':((411,381,420,426),(70,403,78,434)),
 'Hair at nape':((3220,88,3265,98),(2875,88,2920,98)),
 'Belt':((544,336,576,344),(200,332,235,343)),
 'Violet':((686,166,789,258),(99,160,197,261)),
 'Red':((686,166,789,258),(99,160,197,261))
}
def value(im,box):
    areas=box if len(box)==2 else [box]
    a=np.concatenate([np.asarray(im.crop(b)).reshape(-1,3) for b in areas])
    r,g,b=np.median(a,0)
    return np.median(a@[.299,.587,.114]),r/b,[r,g,b]
def measure():
    rows=[]
    for label,(mesh,sprite) in boxes.items():
        name={'Violet':'family_253','Red':'family_770'}.get(label,'compare')+'.jpg'
        old=Image.open(P/'review/stopB'/name)
        new=Image.open(A/name)
        assert new.size==old.size
        stats=[value(im,box) for im,box in [(old,mesh),(new,mesh),(old,sprite)]]
        print(label,*[f'{y:.1f} {rb:.2f} {r:g},{g:g},{b:g}' for y,rb,(r,g,b) in stats],sep='   ')
        rows.append('| '+label+' | '+' | '.join(f'{y:.1f} / {rb:.2f}' for y,rb,_ in stats)+f' | {mesh} | {sprite} |')
    (A/'colour.md').write_text('# Daylight swatches\n\nMedian Y on 0–255 RGB using weights 0.299, 0.587, 0.114 and median R divided by median B. Fixed boxes in compare.jpg except violet and red in family_253.jpg and family_770.jpg. All views are frontal except the nape. Same cameras and exposure at B and B2. Coordinates are left, top, right, bottom with the last two excluded. The lead gave rounded readings without pixel coordinates. The green comparison uses the original display lift on the MM6 column. The families use the native palette. The red sprite box has median blue 1, so its R/B is sensitive to JPEG rounding.\n\n| Sample | STOP B Y / R:B | STOP B2 Y / R:B | Sprite Y / R:B | Model box | Sprite box |\n|---|---:|---:|---:|---|---|\n'+'\n'.join(rows)+'\n')
if __name__=='__main__':measure()
