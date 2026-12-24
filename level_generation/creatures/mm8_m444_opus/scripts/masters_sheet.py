from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]; R=P/'references_hd'
def row(ns,h,o):
    I=[Image.open(R/n).convert('RGB') for n in ns]; I=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in I]; W=Image.new('RGB',(sum(i.width for i in I),h)); x=0
    for i in I: W.paste(i,(x,0)); x+=i.width
    W.save(P/'review/inputs'/o); print(o,W.size)
row(['00_three_quarter.png','02_back.png','03_left.png','04_right.png'],1100,'masters_body.png')
row(['07_head_three_quarter.png','08_head_left.png','10_head_right.png','09_head_back.png'],720,'masters_head.png')
