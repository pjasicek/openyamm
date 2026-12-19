from take6 import sheet
sheet([
    "Good twist. High feet and short free-arm\narc make it look like a march.",
    "Same high pickup at half cadence.\nThe hand lingers at the front.",
    "Side-on guard and a small free swing.\nLess intent coming straight at us.",
    "Clear stride but little counter-turn.\nOnly 8° across the shoulder line.",
    "✓ Walking   /   strong heel strike, long\nfree swing and visible hip drop. Carry\nthe staff beside the forward step.",
    "Weapon guard locks both arms.\nThe free wrist barely moves.",
    "High bound and extreme forward bend.\nThe head leads too far for this chase.",
    "✓ Running   /   longest arm drive and\nstrong back kick. Keep the push, fit\nthe trunk to the upright mage.",
    "✓ Jog   /   clean heel recovery and\nclear elbow drive at chase cadence.",
    "Strong shoulders but a much smaller hip\nturn. Reads as a sprint in place.",
    "Quick turnover. Shorter heel recovery\nand less drive than Standard Run.",
    "✓ Attack   /   front foot takes the load\nas the hips uncoil. Redirect the wide\nsweep to finish at the enemy.",
    "Drops into a ground strike and stays\ndown too long for a ranged release.",
    "Jump and very deep crouch. Shaft\npasses the head on the upswing.",
    "Big rising sweep, finishes leaning\nback with the target out of sight.",
    "Turns away on the backswing. Mostly\nlateral travel, little forward drive.",
    "Reverse sweep. Recoils away from the\ntarget on the useful part of the arc.",
    "Good crouch. Open hand goes almost\nstraight up rather than out.",
    "Overhead slam ends at ground level.\nThe staff swings behind the body.",
    "Clear throw but the body steps back\nand stalls in a long reach.",
    "Free hand cuts down toward the floor.\nShaft follows it across the legs.",
    "✓ Cast   /   loads the knees, coils and\ndrives the open left hand forward.\nStaff stays on the other side.",
    "Long up-and-over arc. Reads more like\na blessing than an aimed spell.",
    "Strong upward salute. Too little turn\nand no outward throw.",
    "Good turn and rise. Reaches up and\nholds the open palm overhead.",
    "Very deep scoop followed by a vertical\nreach. The staff trails behind.",
    "Folds forward first. The rearward\nreaction comes late.",
    "✓ Hit   /   immediate knee give, then\na sharp diagonal snap back. A clear\nsecond dip before recovery.", 
    "Back arch hangs before the pelvis\ndrops abruptly. Late kick is symmetric.",
    "Both feet fly up together. A blast\nknockdown with little knee collapse.",
    "✓ Death   /   chest snaps back, then\nknees buckle in sequence. Hips land\nfirst and the torso rolls across.",
    "Wide swinging turn. Long run-up to\na hard off-axis roll.",
    "Readable snap, but the hips bounce\nhigh and one leg stays tucked up.",
    "Hunched double-over hides the face.\nOnly 24° shoulder travel.",
    "Long stagger with a raised weapon.\nThe blow takes too long to land.",
    "Falls face down after a long lateral\nturn. Staff trapped on the falling side."
])


from donors6 import *
first=Image.open(out/'auditions.png')
rows=[
 ('Walking','guard Walking','Wider turn plus a cleaner roll through\nthe toe. Keep the guard step.'),
 ('Walking',None,'Good arm swing, shorter heel recovery.\nMore bob on the guard.'),
 ('Jog / Run','guard Running','The loaded knee and heel folding up\nbehind him sell the drive from the side.'),
 ('Jog',None,'Less lift behind. The guard drives\nthe opposite shoulder farther.'),
 ('Running',None,'Long step, less shoulder turn. The guard\nreads more clearly from the front.'),
 ('Attack','lichking AttackMelee','Strong overhead arc and a clear dive\nover the lead knee. Mirror the coil.'),
 ('Attack','guard AttackMelee','Strong turn, but the axe falls outside\nthe foot and stays low.'),
 ('Attack',None,'Less back arch and a short one-handed\ncut across the waist.'),
 ('Cast','evilsorcerer AttackRanged','Keep the raised gather and deep drop.\nHis two fists finish too low alone.'),
 ('Cast','lichking ResurrectSpell','Keep the reaching staff and turn.\nTrim the long extended hold.'),
 ('Cast',None,'Shallow lunge. Shoulder cloth balloons\nwhen the palm rises.'),
 ('Hit','dookmilitia Hit2','Big diagonal snap, leg gives, opposite\narm flies out. Clear at first glance.'),
 ('Hit','lich Hit','Good arch but the free arm hangs\nas the staff side rises.'),
 ('Hit','evilsorcerer Hit','The chest turns late and the stagger\nreads as a sideways dodge.'),
 ('Hit',None,'Fast dip. The arm and head barely\nseparate in front view.'),
 ('Death','dookmilitia Death','Hit, turn and one-sided collapse with\nthe far leg and hand trailing.'),
 ('Death','clansoldier Death','Both arms stay up on the descent.\nShield-side elbow holds its guard.'),
 ('Death','evilsorcerer Death2','Long anticipation, broad two-arm\nfall and a late landing.'),
 ('Death',None,'The legs split as the hips lower.\nThe fall reads like sitting down.')]
picks={0,2,5,8,9,11,15}
height=88+len(rows)*170
pic=Image.new('RGB',(2384,height+first.height),'#17212b')
pic.paste(first,(0,height))
draw=ImageDraw.Draw(pic)
draw.text((18,10),'FREE HAVEN    /    6A     •     MM9 on the mage     /     Front and right at each phase',font=font(24,True))
draw.text((18,49),'Teal marks final sources above the library survey. Rough transfers show donor motion before aim, contact fixes and foot locks. Checks below mark the earlier shortlist.',font=font(18))
for j,(role,name,why) in enumerate(rows):
    y=88+170*j
    keep=j in picks
    draw.rectangle((0,y,397,y+165),fill='#19635e' if keep else '#242f3b')
    draw.text((12,y+11),role.upper()+('    /    MM9' if name else '    /    FIRST PASS'),font=font(15,True),fill='#aff2e0' if keep else '#a4b9ce')
    draw.text((12,y+43),name or chosen[role],font=font(18,True))
    draw.multiline_text((12,y+85),why,font=font(17),spacing=6,fill='#dce6ee')
    if name:im=Image.open(w/(name+'.png'))
    else:
        orig=Image.open(w/'library'/(role+'6.png'))
        im=Image.new('RGB',(1984,166))
        for t,k in enumerate(np.linspace(0,9,8).round().astype(int)):
            for v in range(2):
                im.paste(orig.crop((180*k,272*v,180*k+180,272*v+272)).resize((124,166)),(124*(t*2+v),0))
    pic.paste(im,(400,y))
assert len(alltakes)==36
pic.save(out/'auditions.png')
