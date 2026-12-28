"""Direct comparisons at matched cameras, with the accepted guard as a light reference."""
from posed import board,OUT,C,Image
guard=C/'mm7_m406_astra/review/ingame'
cells=[]
for label,old,new,ref,key in (
    ('Close','old_day','day','after_s6','01-close'),
    ('Near','old_day','day','after_s6','02-near'),
    ('Fight','before_fight','fight','after_s6_fight','fight_06'),
    ('LOD2','old_lod2','lod2','after_lod2','02-near'),
    ('LOD3','old_lod3','lod3','after_lod3','02-near')):
    for folder,caption,id in [(OUT.parent/'ingame'/old if old=='before_fight' else OUT.parent/'stopB/game'/old,'Old m470',key if label!='Fight' else 'fight_03'),
                              (OUT/'game'/new,'Candidate m470',key if label!='Fight' else 'fight_04'),
                              (guard/ref,'Reference m406',key)]:
        pic=Image.open(folder/(id+'.png')).convert('RGB')
        assert pic.width>=1200
        pic=pic.resize((1600,900),Image.Resampling.LANCZOS)
        start=300 if label=='Close' else 170 if label=='Fight' else 210
        pic=pic.crop((100,start,1500,start+600)).resize((910,390),Image.Resampling.LANCZOS)
        cells.append((pic,f'{caption}    {label}'))
board('game_compare',cells,3)
