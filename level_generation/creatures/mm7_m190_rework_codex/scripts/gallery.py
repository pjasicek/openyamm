"""Review sheets assembled from the captured browser pixels and the game tour."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
p=Path(__file__).resolve().parents[1]
review=p/'review'
reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold=reg.replace('.ttf','-Bold.ttf')
def sheet(dest,title,caption,rows,width,height):
    out=Image.new('RGB',(16+(width+12)*len(rows[0]),76+(height+38)*len(rows)),(24,27,30))
    d=ImageDraw.Draw(out);d.text((12,8),title,font=ImageFont.truetype(bold,23),fill='white')
    d.text((12,40),caption,font=ImageFont.truetype(reg,15),fill=(199,211,216))
    for j,row in enumerate(rows):
        for i,(tag,f,crop) in enumerate(row):
            im=f.copy() if isinstance(f,Image.Image) else Image.open(f).convert('RGB')
            if crop:im=im.crop(crop)
            im.thumbnail((width,height),Image.Resampling.LANCZOS)
            x=12+(width+12)*i;y=70+(height+38)*j
            d.text((x,y),tag,font=ImageFont.truetype(bold,15),fill='white');out.paste(im,(x+(width-im.width)//2,y+23))
    out.save(review/dest,quality=91,subsampling=0)
roles=['Standing','Walk2','Attack','Hit'];names=['Soldier','Lieutenant','Commander']
files=['standing','walking','attack_melee','hit']
rows=[[(f'{name}   {role}',review/f'matched/{i+229}_{file}.png',None) for role,file in zip(roles,files)] for i,name in enumerate(names)]
sheet('matched-poses.jpg','MM7 Dwarves  |  Before and after','Each pair shares one camera. Installed body on the left, fitted MM9 motion on the right.',rows,375,236)
def game_pair(prefix,sides):
    frames=review/'game/frames';crop=(235,70,870,745)
    pair=Image.new('RGB',(2*(crop[2]-crop[0]),crop[3]-crop[1]))
    for j,side in enumerate(sides):
        im=Image.open(next(frames.glob(f'*-{prefix}_{side}.png'))).convert('RGB').crop(crop)
        pair.paste(im,(j*im.width,0))
    return pair
rows=[[(f'{name}   {role}',game_pair(f'{letter}_{role}',('before','after')),None) for role in roles] for name,letter in zip(names,'ABC')]
sheet('game-poses.jpg','Staged OpenYAMM  |  Before and after','Fixed camera in 7d05.blv. Each pair uses the same floor, lights and tier scale. Original frames retain the HUD.',rows,375,200)
rows=[[(name,review/f'matched/{i+229}_face.png',None) for i,name in enumerate(names)],
      [(name,review/f'matched/229_{name}.png',None) for name in ('grip','boots','skirt')],
      [(name+'   contact',review/f'matched/{i+229}_contact.png',None) for i,name in enumerate(names)]]
sheet('details.jpg','Equipment and contact  |  Before and after','Helmet, jaw and beard across tiers. Soldier grip, boot and skirt. All tiers at the axe strike.',rows,480,295)
rows=[[(f'LOD{i}   visible / shadow geometry',game_pair(f'LOD{i}',('visible','proxy')),None) for i in r] for r in ((0,1),(2,3))]
sheet('lods.jpg','Staged OpenYAMM  |  Four mesh levels','Left uses the forced colour mesh. Right renders the matching shadow mesh in the colour pass for direct silhouette inspection.',rows,550,292)
run=json.loads((review/'game/run.json').read_text())
assert Path(run['request']['assets']).resolve()==(p/'work/runtime_root').resolve()
log=(review/'game/engine.log').read_text()
assert log.count('saved screenshot:')==35 and log.count('Model scrubbed.')==32
assert not any('Failed' in line or 'Unknown' in line for line in log.splitlines() if 'tour console:' in line)
from hashlib import sha256
from PIL import ImageChops,ImageStat
metrics=review/'metrics'
def read(name):return json.loads((metrics/name).read_text())
cook=read('cook.json');body=sha256((p/'export/mm7_m190.glb').read_bytes()).hexdigest()
assert cook['candidate']['source_sha256']==body
assert len(list((review/'game/frames').glob('*.png')))==35
assert len(list((review/'matched').glob('*.png')))==26
for letter in 'ABC':
    for role in roles:
        im=game_pair(f'{letter}_{role}',('before','after'))
        w=im.width//2
        diff=ImageChops.difference(im.crop((0,0,w,im.height)),im.crop((w,0,2*w,im.height)))
        assert max(ImageStat.Stat(diff).mean)>1,(letter,role)
checks=read('viewer-check.json')
assert not checks['failed'] and not checks['consoleErrors'] and checks['switched']==33
assert '276 descriptors on 71 models, 0 refused' in (metrics/'runtime-validation.log').read_text()
gait=read('gaits.json');excess=read('all-region-excess.json');skirts=read('skirt.json')
arms=[side for pair in read('arms.json')['clips'].values() for side in pair.values()]
contact=read('contacts.json')
receipt=dict(body_sha256=body,axe_sha256=cook['axe']['source_sha256'],paired_same_transform=True,
             game_exposures=35,viewer_captures=26,viewer_switches=checks['switched'],
             attack_ratio=read('summary.json')['motion_ratio'],region_excess_max=max(max(x.values()) for x in excess.values()),
             signed_exterior_skirt_max_cm=max(x['max_cm'] for x in skirts['candidate'].values()),
             arm_or_hand_penetration_cm=max(max(s['hand_in_body_cm'],s['forearm_in_body_cm']) for s in arms),
             axe_body_or_floor_penetration_cm=max(max(s['axe_body_inward_cm'][0],s['axe_below_floor_cm'][0]) for s in contact.values()),
             floor_failures=sum(bool(s['problems']) for s in gait['floor']),
             gait_flags=sum(s['flagged'] for mode in ('standard','maw') for s in gait[mode]),
             trusted_strides=[s['clip'] for s in gait['strides'] if s['trusted'] and not s['flagged'] and not s['doubtful']],
             validator='276 MM7 descriptors on 71 models, 0 refused',expense_credits=read('expenses.json')['spent'])
assert receipt['attack_ratio']>=.9 and receipt['region_excess_max']<=12 and len(receipt['trusted_strides'])==3
(metrics/'review.json').write_text(json.dumps(receipt,indent=2)+'\n')
