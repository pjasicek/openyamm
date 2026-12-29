"""All 56 frames with what the game shows them for and the face she makes: python overview.py <out.png>

The first line is the use (docs/modding/PORTRAIT_FRAMES.md), the second one her face.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

FACES = {
    1: ('Normal', 'calm'), 2: ('Cursed', 'disgust and pain'), 3: ('Weak', 'weary'), 4: ('Asleep', 'sleeps'),
    5: ('Afraid', 'startled'), 6: ('Drunk', 'tipsy smile'), 7: ('Insane', 'wild delight'),
    8: ('Poisoned', 'sick, poison green'), 9: ('Diseased', 'fever and sores'), 10: ('Paralyzed', 'frozen surprise'),
    11: ('Unconscious', 'bruised, eyes shut'), 12: ('Stoned', 'turned to stone'), 13: ('Blink', 'eyes shut'),
    14: ('Idle: wink', 'hint of a smile'), 15: ('Idle: mouth', 'neutral'), 16: ('Idle: lips', 'about to speak'),
    17: ('Look up', 'eyes up'), 18: ('Look right', 'eyes right'), 19: ('Look left', 'eyes left'),
    20: ('Look down', 'eyes down'), 21: ('Idle: mouth', 'smiles, teeth show'), 22: ('Idle: "ah"', 'mouth open'),
    23: ('Idle: "a"', 'mouth half open'), 24: ('Idle: "oh"', 'small round mouth'),
    25: ('No: shakes head', 'turned left'), 26: ('No: shakes head', 'turned right'),
    27: ('No: shakes head', 'turned left'), 28: ('No: shakes head', 'turned right'),
    29: ('No: shakes head', 'turned left'), 30: ('Yes: nods', 'head up'), 31: ('Yes: nods', 'head down, dark look'),
    32: ('Yes: nods', 'head up, eyes up'), 33: ('Yes: nods', 'head down, eyes down'), 34: ('Dodges', 'startled'),
    35: ('Dodges', 'jerks aside'), 36: ('Dodges', 'ducks'), 37: ('Hit (one of three)', 'in pain'),
    38: ('Hit (one of three)', 'bleeds a little'), 39: ('Hit (one of three)', 'half dead'),
    40: ('Hits, finds, greets', 'soft smile'), 41: ('Hits, finds, greets', 'broad smile'),
    42: ('Shoots; fails', 'a little sad'), 43: ('Casts a spell', 'determined'), 44: ('Trap, party hurt', 'worried'),
    45: ('Trap, party hurt', 'clenches her teeth'), 46: ('Identify failed', 'puzzled'),
    47: ('Begs; in prison', 'close to tears'), 48: ('Trades; skill up', 'sly smirk'),
    49: ('Almost dead; yells', 'cries for help'), 50: ('Level up; success', 'laughs in delight'),
    51: ('Misses; annoyed', 'sceptical'), 52: ('Misses; reads', 'doubts, one brow up'), 53: ('Misses', 'grim'),
    54: ("Won't budge", 'pushes hard'), 55: ('Drunk in tavern', 'roars with laughter'),
    56: ('Greets at night', 'hearty call')}
COLUMNS, W, H, TEXT = 8, 236, 316, 58
bold, plain = (ImageFont.truetype(name, 20) for name in ('arialbd.ttf', 'arial.ttf'))
sheet = Image.new('RGB', (COLUMNS * W, -(-len(FACES) // COLUMNS) * (H + TEXT)), (150, 170, 190))
draw = ImageDraw.Draw(sheet)
for n, (use, face) in FACES.items():
    x, y = (n - 1) % COLUMNS * W, (n - 1) // COLUMNS * (H + TEXT)
    assert draw.textlength(f'{n:02} {use}', bold) < W - 6 and draw.textlength(face, plain) < W - 6, n
    draw.text((x + W / 2, y + 6), f'{n:02} {use}', fill=(0, 0, 0), font=bold, anchor='mt')
    draw.text((x + W / 2, y + 31), face, fill=(30, 40, 90), font=plain, anchor='mt')
    picture = Image.open(f'frames/girlg{n:02}.png').resize((W, H), Image.LANCZOS)
    sheet.paste(picture, (x, y + TEXT - 6), picture)
sheet.save(sys.argv[1])
