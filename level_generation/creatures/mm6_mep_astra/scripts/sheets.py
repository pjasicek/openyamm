"""Native crops. Never stretch the distance shots or rescale the comparison actors."""
from clay import bg,plate
from inputs import work,out,json,np,Image
from tier_ramps import families,LUMA
src=work/'lit3'
dest=out/'s3'
def tile(key,box=None):
    im=Image.open(src/f'{key}.png').convert('RGBA')
    if box:im=im.crop(box)
    return bg(im)
def row(title,keys,box=None):
    return title,[tile(k,box) for k in keys.split()]
def tiers(kind,box=None):
    return [tile(f'{t}_{kind}',box) for t in 'abc']
def sheet(name,*rows):
    for title,tiles in rows:assert len({im.height for im in tiles})==1
    path=dest/f'{name}.png'
    plate(rows,path)
    w,h=Image.open(path).size
    print(name,w,h)
    assert w<=1500 and h<=1340
old=Image.open(out/'ingame/before_2m/01-close.png').convert('RGB').crop((692,398,898,628))
sheet('01_distance',
    ('2 m     Existing game capture A     /     Raw paint     /     A     /     B     /     C     ·     Blender studio from column two',
     [old,tile('raw_a_game_0')]+tiers('game_0')),
    ('2 m     −36° and +36° per tier     ·     A     /     B     /     C',
     [tile(f'{t}_game_{a}',(18,0,188,230)) for t in 'abc' for a in [-36,36]]),
    ('70 px from crown to beard     ·     Raw     /     A     /     B     /     C     ·     front and both turns',
     [tile('raw_a_tiny_0')]+[tile(f'{t}_tiny_{a}') for t in 'abc' for a in [0,-36,36]]),
    row('7.5 m     ·     Raw     /     A     /     B     /     C','raw_a_far a_far b_far c_far'))
sheet('02_portraits',('2 m tight crop     ·     A     /     B     /     C',tiers('face_0')),
      ('−36°     ·     eyebrow, lid, ear and sideburn',tiers('face_-36')))
sheet('03_raw',
      row('4K Meshy colour at left     /     Finished A at right     ·     same lens and lighting','raw_a_face_0 a_face_0'),
      row('Jaw and collar','raw_a_face_-36 a_face_-36'),
      row('Buttons and waistband','raw_a_trim a_trim',(0,63,385,340)))
body=(26,0,432,840)
sheet('04_tiers',('A     /     B     /     C     ·     Standing at frame zero with the source staff',tiers('armed',body)))
sheet('05_turns',('32°     ·     A     /     B     /     C',tiers('angle')),
      ('Rear     ·     wrap tails, cuffs and heels',tiers('back')))
sheet('06_neck',row('Neck and collar     ·     Raw     /     A     /     B rear     /     C','raw_a_neck a_neck b_nape c_neck',(0,0,350,350)),
      row('Look extremes     ·     A −40° / +16°     ·     B neutral     ·     C +40° / −16°',
          'a_look_-40_16 b_face_-36 c_look_40_-16',(0,0,365,364)),
      row('Root of beard, jaw and back of wrap     ·     A +68°     /     C −75°','a_face_68 c_face_-75'))
sheet('07_trim',('Button rims     ·     A     /     B     /     C',tiers('button')),
      ('Waist, front edge and knot',tiers('trim')),
      ('Underside of the hem and tassel ends',tiers('edge')))
sheet('08_cuffs',('Under the staff arm     ·     A     /     B     /     C',tiers('cuff')),
      ('Free arm and turned cuff',tiers('elbow')),
      ('Profile and cuff placement',tiers('side')))
sheet('09_contacts',row('Grip and palm     ·     Raw then A for each','raw_a_grip a_grip raw_a_palm a_palm'),
      ('B grip     /     C fingers     /     B underside of coat and tassels',
       [tile('b_fist'),tile('c_hand'),tile('b_hem',(0,0,465,342))]),
      row('Front straps and rear heels     ·     A     /     C','a_feet c_heel'))
sheet('10_lineup',('Standing     ·     Pman     /     Mep A     /     Pmn2     ·     common floor, 456.5 px per metre',
      [tile('pman',(83,0,399,840)),tile('a_armed',body),tile('pmn2')]))
sheet('11_body',row('Raw Meshy colour     /     Finished A','raw_a_front a_front'),
      row('Sandals and shins','raw_a_feet a_feet'))
# Same orthographic front view and fixed patches for all variants.
boxes=dict(turban=(221,70,260,88),cheek=(222,113,231,122),beard=(228,149,251,178),coat=(178,212,193,256),
           sash=(227,317,257,347),trousers=(158,517,193,578),forearm=(370,382,387,409))
record=dict(boxes=boxes)
for i,tier in enumerate('abc'):
    im=Image.open(src/f'{tier}_front.png')
    result={}
    for k,box in boxes.items():
        patch=np.array(im.crop(box)).reshape(-1,4)
        assert patch[:,3].min()==255,(tier,k)
        rgb=patch[:,:3].mean(0)
        luma=float(rgb@LUMA)
        saturation=float(np.ptp(rgb)/rgb.max())
        stats=dict(rgb=rgb.round(2).tolist(),luma=round(luma,2),saturation=round(saturation,3))
        if k in families:
            target=families[k]
            stats['luma_error_pct']=round(100*(luma/target[2][i]-1),2)
            assert abs(stats['luma_error_pct'])<10 and abs(saturation-target[3][i])<.055,(k,tier,stats)
        else:assert luma>70 and rgb[0]>rgb[1]>rgb[2]
        result[k]=stats
    record[tier]=result
(dest/'studio.json').write_text(json.dumps(record,indent=2))
