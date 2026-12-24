"""Old HD masters side by side, body and head."""
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; R=P.parent/'mm6_thf_rebuild_claude'
def row(fs,h,out):
    ims=[Image.open(f).convert('RGBA') for f in fs]; r=[]
    for i in ims:
        b=Image.new('RGBA',i.size,(120,124,130,255)); b.alpha_composite(i); b=b.convert('RGB'); r.append(b.resize((int(b.width*h/b.height),h),Image.LANCZOS))
    o=Image.new('RGB',(sum(i.width for i in r),h)); x=0
    for i in r: o.paste(i,(x,0)); x+=i.width
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size,[i.size for i in ims])
row(sorted((R/'references_hd').glob('0*.png')),1000,'masters_body')
row(sorted((R/'references_head').glob('0*.png')),700,'masters_head')
