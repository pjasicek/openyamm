"""The half-orc's portrait in words for portrait_paint.py and portrait_frames.py (source/portrait_master.png).

Taken over from the elf girl's (mm6_elf_girl_20261228); TEETH goes only to the frames that show
the upper teeth: in every prompt it opened the closed mouths as well.
"""
TEETH = (' Her teeth are exactly those of image 2: pointed upper canines, and pointed lower canines that stand up '
         'clearly above the lower front teeth, a little shorter than the upper ones. No tusks.')
# whose mouth shows Qwen her teeth: clenched as in 54, else the open one of dolls/girlg/qwen_teeth_open.png
MODEL = {2: 54, 45: 54}
# a mouth that is hardly open: with TEETH the canines hung over the lower lip like a vampire's (the user: no)
LIPS = (' Of her teeth only the lower edge of the upper front teeth shows as a narrow, even, natural white row in the '
        'shadow under the upper lip; no fangs, no pointed or long teeth, nothing touches or overlaps the lower lip.')
SICK = (6, 8, 9)  # drunk, poisoned and diseased: patches of another colour belong to them
IRIS = {20: 0.75}  # looking down: the irises lie in the shadow of the lids
TINT = {8: (0.87, 0.85)}  # poisoned: a poison green, less red and blue in the skin than her own
FACE = {39: 38}  # the painting came out larger than the one it was painted from: only its face, laid on that one
PLACED = (35, 37, 38, 39)  # painted from a laid frame: cut where they were painted
EYES = (13,)  # blinking: frame 01 with only the eyes of the painting, so that nothing else moves
MOUTH = (15, 16, 21, 22, 23, 24, 40)  # speaking and calm: frame 01 with only the mouth and chin of the painting
CALM = (42,)  # the other way round: the painting with the mouth of frame 01, every painted one was too tearful
GAZE = {17: (0, -9, 5), 18: (17, 0), 19: (-17, 0)}  # frame 01 with her irises moved (eyes.py): across, down, lids up
# as MOUTH, but the lids and brows of frame 01 raised (brow.py; True: only the right brow)
WIDE = {5: (11, 1), 10: (8, 0.8), 14: (0, 0.75, True), 34: (11, 1)}
PEEK = 10  # frame 36 is this frame sinking out of the picture
# frames painted from the master: size, and how far down they are laid (frame pixels); no ear leaves the oval
HOME = {25: (1, 0), 26: (1, 0), 27: (1, 0), 28: (1, 0), 29: (1, 0)}
# head up or down (tilt.py): the frame whose head is tilted back, degrees (from 15 on she looks squashed), how much
# lower the chin of its open mouth stands, and for frame 01 where she looks (as in GAZE)
TILTED = {30: (1, 8, 0, (0, 3)), 32: (1, 11, 0, (0, -6, 3)),
          31: (53, -9, 0, None), 33: (20, -12, 0, None)}
OPEN = ' Her eyes look natural as in image 1: black pupils, amber irises that do not glow, short fine lashes.'
SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
QUARTER = ('Her head is turned only a little, about twenty degrees, to the left side of the picture; the face stays '
           'broad and in the middle, both cheeks and both eyes are fully visible, and her braids hang close beside '
           'the neck on both sides, without a gap to the cheek. Her eyes are not turned with the head: she looks the '
           'viewer straight in the eye, eye contact, both amber irises point into the camera lens, so they sit nearer '
           'to the right corners of the eyes and more white shows on the left side of them. A questioning, sceptical '
           'expression: the eyebrow on the left side is raised in an arch, the other one is lowered, mouth closed.')
STILL = {
    2: ('She is cursed and full of disgust and pain: the nose is wrinkled hard, the upper lip pulled up in a grimace '
        'of revulsion so that the clenched teeth show, the eyebrows drawn down and together, both eyes '
        'narrowed, the cheeks pushed up. Not a smile, not happy.'),
    3: ('She is weary and a little bored: the fringe covers the forehead exactly as in image 1, no frown, eyebrows '
        'raised a little, heavy half lowered lids over amber irises that look at the viewer, lips slightly parted.'),
    5: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    6: ('She is tipsy after a few cups of wine and in a merry mood: heavy, half lowered, dreamy lids over amber irises '
        'that look at the viewer, one eyebrow lazily raised, a silly, happy, lopsided smile with closed lips, one '
        'corner of the mouth higher than the other. Her skin stays green, with only a faint, hardly visible, soft warm '
        'flush on the cheeks and nose, no make-up, no rouge. No teeth visible. Natural, charming, not mad, not angry.'),
    7: 'She is wildly delighted: eyes very wide open, eyebrows high, a very wide open laughing mouth with teeth.',
    8: ('She is poisoned and sick: her skin has a pale olive green tint with natural light and shade, slightly '
        'darker green around the tired half open eyes, no black make-up, amber irises, lips pale and parted, '
        'the upper teeth visible. The hair stays black.'),
    9: ('She is ill with fever: her skin stays green all over, but duller and paler, with a light film of sweat; '
        'only the cheeks, the tip of the nose and the rims of the eyes are flushed a dull dark red. Tired half open '
        'amber eyes, dry closed lips, no teeth visible, a few damp strands of black hair at '
        'the temples. Only four small dark red sores in the whole face: one on the forehead, one on each cheek, one on '
        'the chin; no other spots. No blood, no make-up.'),
    10: ('She is surprised: eyebrows raised, eyes wide open, the mouth almost closed, only a small gap between the '
         'lips.'),
    13: SHUT + ' Mouth closed, calm.',
    14: 'The eyebrow on the right side of the picture is raised high, a hint of a smile, lips closed.',
    15: 'Calm neutral face, no smile, the lips relaxed and just touching, no teeth visible.',
    16: 'She looks straight at the viewer, the lips slightly parted and pushed forward as if about to speak.',
    20: ('She looks down without moving her head: the upper lids are lowered far, in both eyes the iris is at the '
         'bottom, resting on the lower lid.'),
    21: ('She bites her lower lip: two upper front teeth rest visibly on the middle of the lower lip, which is '
         'drawn in under them, all of them ordinary flat teeth, no fangs; a shy little smile.'),
    22: ('She says a calm, short "ah" as at the doctor: the lips open to a small upright oval as high as the nose is '
         'wide, the edges of the upper teeth just visible, cheeks, eyes and eyebrows relaxed, the chin only a little '
         'lower than in image 1.'),
    23: 'Her mouth is half open as if speaking, upper teeth visible.',
    24: ('She says a soft "oh": her full lips are pushed forward and rounded into one small, even, circular opening in '
         'the middle of the mouth, as wide as her nose tip, with the same soft lip all around it. Eyes, lids and '
         'eyebrows are exactly as in image 1. No teeth visible.'),
    34: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    40: 'She smiles softly and warmly, the lips stay fully closed, no teeth visible.',
    41: 'She smiles broadly with visible upper teeth.',
    42: ('She is a little sad and disappointed. Her eyebrows are slim, fine and softly curved, made of single hairs, '
         'only their inner ends are raised slightly; no thick black bars. Soft, sad amber eyes look at the viewer. The '
         'mouth is closed and relaxed, with the same lip colour and the same full lip shape as in image 1; the mouth '
         'is a straight line and its corners stay level. Subtle and natural, like a photograph of a real person, no '
         'grimace, no wrinkles.'),
    43: ('She concentrates on casting a spell: a firm, determined, fierce look straight at the viewer, the eyebrows '
         'drawn down a little, the eyes slightly narrowed, the chin firm, the closed lips keep the natural shape of '
         'image 1 and the mouth is a straight line, the corners of the mouth do not turn down. Natural, not '
         'exaggerated, not sulking.'),
    44: 'She is worried and astonished: inner eyebrows raised, lips form a small O.',
    45: ('She is embarrassed and tense: an uneasy forced grin with clenched teeth, the inner ends of the eyebrows '
         'raised and drawn together, worried open eyes. Not happy.'),
    46: ('She is puzzled and has no idea what she is looking at: both eyebrows raised and slightly drawn together, '
         'both eyes equally open and looking straight at the viewer, the closed lips pressed together and pushed a '
         'little to one side. No teeth visible.'),
    47: 'She is sad and close to tears: inner eyebrows raised, lower lip pushed up, corners of the mouth turned down.',
    48: ('She has just tricked somebody and enjoys it: a sly crooked smirk with closed lips, the mouth corner on the '
         'right side of the picture pulled up, eyes open and bright, looking straight at the viewer; the eyebrow on '
         'the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left side is '
         'low.'),
    49: ('She calls for help in despair: the inner ends of the eyebrows drawn up and together, both eyes wide open '
         'with fear and pleading, looking at the viewer, the mouth open in a desperate call, higher than wide, the '
         'corners of the mouth not pulled up. Not a smile, not a laugh, no cheer, no anger. Her cheeks are dry, no '
         'tears. Her skin is as clean and smooth as in image 1.'),
    50: 'She laughs in delight: eyes wide open, mouth very wide open with visible upper teeth.',
    51: 'She is sceptical: eyes narrowed, eyebrows drawn together, mouth closed.',
    52: ('She doubts what she hears and looks straight at the viewer, both irises in the middle of the eyes: the '
         'eyebrow on the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left '
         'side is pressed down low, mouth closed and a little crooked.'),
    53: 'She strains with effort: eyebrows drawn low and together, eyes narrowed, the lips pressed inwards.',
    54: ('She pushes with all her might against something heavy that does not move: the eyebrows drawn hard down and '
         'together with a short crease between them, the eyes squeezed to narrow slits, the upper and lower teeth '
         'clenched firmly on each other in a natural bite, the upper front teeth cover the upper half of the lower '
         'ones, the lips drawn back, the jaw and the chin keep the narrow shape and the length of image 1, the nose '
         'slightly wrinkled. Natural skin colour, dry skin. No tears, no sweat, not sad, no smile.'),
    55: ('She roars with laughter, tipsy and merry: ' + SHUT + ' Cheeks raised, the mouth very wide open in a loud '
         'laugh, the upper teeth visible, the tongue lies flat and low in the shadow behind the lower teeth.'),
    56: ('She calls out loudly and heartily to a friend across the street: lively open eyes that look at the viewer, '
         'both eyebrows raised a little, the mouth wide open in a loud, friendly call, higher than wide. Not '
         'frightened, not angry, no laugh, no wrinkles on the forehead.'),
}
TURNED = {25: QUARTER}  # then prompts/gaze.txt on the mirrored painting: only the eyes, back to the viewer
MIRRORED = {26: 25, 28: 25}  # Qwen turns the head well to the left only
SAME = {27: 25, 29: 25}
# eyes and mouth (x, y) in the 708x948 pixels of the master and where they lie in the frames with the head on its side
MARKS = {1: ((243, 438), (461, 438), (349, 671)),
         4: ((204, 540), (390, 465), (366, 708)), 35: ((264, 450), (466, 516), (286, 700)),
         37: ((206, 480), (410, 414), (386, 666)),
         38: ((226, 420), (413, 353), (382, 584))}
# painted from another finished frame, which is first laid on the original's MARKS: frame, words
POSED = {
    35: (1, 'She flinches in sudden alarm and jerks her head aside to dodge a blow: both eyebrows shoot up high in '
            'fright, both eyes are torn wide open, white shows above the irises, she looks at the viewer, the lips '
            'open in a small round gasp, dark inside, no teeth visible. Her eyebrows stay soft and as slim as in '
            'image 1. Frightened, not questioning.'),
    37: (1, 'She has been hit and suffers: tired amber eyes, eyebrows drawn together in pain, the lips '
            'a little open, dark between them, no teeth visible.'),
    38: (1, 'She has been hit hard: both eyes half open with visible amber irises, tired, the lips a little open in '
             'pain, dark between them, no teeth visible; a little dark crimson red blood, matt and opaque, at the '
             'corner of the mouth on the right side of the picture, a short smear not longer than the lip is high. The '
             'chin and the neck are clean, no falling drops. No jewellery, no gold.'),
    39: (38, 'She has been beaten unconscious. ' + SHUT + ' The closed lid of the eye on the right side of the picture '
             'is a little swollen, with a soft, faded violet and brown bruise around it like after a punch; no blood '
             'at the eye. A short red graze on the cheekbone below it, a few fine scratches on the cheek on the left '
             'side of the picture, the dark red blood at the corner of the mouth stays. The jaw is slack, the lips a '
             'little apart, no teeth visible. The rest of her skin keeps its natural green.'),
}
LOOKS = ('the same woman with the same strong face, the same olive green skin on face, ears and neck, bright amber '
         'eyes, black slanting eyebrows made of single hairs, the same black hair with the fringe of separate strands '
         'and the long thin braids at both sides of the neck, the same long pointed green ears, no jewellery, the '
         'same light, the same flat grey background. Real green skin with fine pores, no painting, no 3D render, no '
         'make-up.')
POSE = ('A real photograph. Change only the expression of the half-orc woman in image 1: {0} Everything '
        'else stays exactly as in image 1: the same tilt of the head and the same angle of view, the same position and '
        'size, ' + LOOKS)
TURN = ('A real photograph. Turn the head of the half-orc woman in image 1 slightly: {0} The rest is as in image 1: '
        'the same size of the head in the picture, ' + LOOKS)
EDIT = ('A real photograph. Change only the expression of the half-orc woman in image 1: {0} Everything '
        'else stays exactly as in image 1: the same frontal head position, size and outline, ' + LOOKS)


def with_teeth(words):
    if 'no teeth' in words.lower() or 'no fangs' in words:
        return words
    wide = any(word in words for word in ('laugh', 'grin', 'smiles broadly', 'very wide open', 'clenched'))
    return words + TEETH if wide else words + LIPS if 'teeth' in words else words


STILL = {i: with_teeth(words) + (OPEN if i in (7, 41, 50, 56) else '') for i, words in STILL.items()}
POSED = {i: (source, with_teeth(words)) for i, (source, words) in POSED.items()}
