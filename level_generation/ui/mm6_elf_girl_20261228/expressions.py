"""The elf girl's portrait in words for portrait_paint.py and portrait_frames.py (master: work/master.png, seed 8)."""
SKIN = {8: 0.42}  # poisoned: share of her own skin colour in the painting's tint (the user: less)
PLACED = (4, 37, 38, 39)  # painted from a laid frame: cut where they were painted
BACK = 60  # not a frame: her head thrown back, which 32, 38 and 55 are painted from
TILT = (30, 31, 33, BACK)  # posed frames whose angle of view changes
# another woman with the expression wanted, Qwen's image 2: girlb's photographic frame and an MM7 portrait
MODEL = {2: 'source/girlb02.png', 49: '../../../assets_dev/engine/icons_x2/9pc60-49.png'}
EYES = (13, 17)  # blinking and looking up: frame 01 with only the eyes of the painting, so that nothing else moves
PEEK = 10  # frame 36 is this frame sinking out of the picture
# frames painted from the master: size, and how far down they are laid (frame pixels); no ear leaves the oval
HOME = {25: (1, 0), 26: (1, 0), 27: (1, 0), 28: (1, 0), 29: (1, 0), 31: (1, 0), 33: (0.95, 0),
        30: (1.08, 8), 32: (1.08, 14), 35: (1, 0), 55: (1.08, 14)}
SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
LOOK = ('Only her eyeballs move, she glances out of the corner of her eyes to the {0} edge of the picture: both '
        'light blue irises sit in the {0} corners of the eyes, the white shows on the {1} side of them. Her head '
        'does not turn at all: the nose, mouth and chin still point straight into the camera, both pointed ears '
        'stay visible.')
QUARTER = ('Her head is turned only slightly, about twenty-five degrees, to the {0} side of the picture; the face '
           'stays broad and in the middle, both cheeks are visible, and blonde hair falls down on both sides of the '
           'face, also beside the cheek on the {0}. Her eyes look straight into the camera with a questioning, '
           'sceptical expression: the eyebrow on the {0} side is raised high in an arch, the other one is lowered, '
           'mouth closed.')
ABOVE = ('Her head is bowed forward. The camera stands above her, higher than her forehead, and points down at her: '
         'much of the crown with the middle parting shows above the headband, the forehead is long, the chin small '
         'and low, the nose hides part of the upper lip; her long blonde hair falls down on both sides of the neck. '
         'The head stays in the middle of the picture, small enough that both whole ears are inside it. ')
AS_MODEL = ('with exactly the facial expression of the woman in image 2; only her expression, not her face, hair, '
            'headband or skin')
STILL = {
    2: ('She is cursed and full of disgust and pain, ' + AS_MODEL + ': the nose is wrinkled hard, the upper lip '
        'pulled up in a grimace of revulsion so that the clenched teeth show, the eyebrows drawn down and together, '
        'both eyes narrowed, the cheeks pushed up. Not a smile, not happy.'),
    3: ('She is weary and a little bored: smooth forehead without any frown, eyebrows raised a little, heavy half '
        'lowered lids over light blue irises that look at the viewer, lips slightly parted.'),
    5: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    6: ('She is tipsy after a few cups of wine and in a merry mood: heavy, half lowered, dreamy lids over light blue '
        'irises that look at the viewer, the eyebrows lazily raised, a silly, happy, lopsided smile with closed lips, '
        'one corner of the mouth higher than the other. The cheeks and the tip of the nose are softly flushed. No '
        'teeth visible. Natural, charming, not mad, not angry.'),
    7: 'She is wildly delighted: eyes very wide open, eyebrows high, a very wide open laughing mouth with teeth.',
    8: ('She is poisoned and sick: her skin has a pale olive green tint with natural light and shade, slightly '
        'darker green around the tired half open eyes, no black make-up, light blue irises, lips pale and parted, '
        'the upper teeth visible. The hair stays blonde.'),
    9: ('She is ill with fever: flushed reddish blotchy skin with a light film of sweat, reddish brown shadows under '
        'the tired half open light blue eyes, dry parted lips with the upper teeth just visible, a few damp strands of '
        'blonde hair at the temples. Only five small red sores in the whole face: two on the forehead, one on each '
        'cheek, one on the chin; no other spots. No blood, no make-up.'),
    10: ('She is surprised: eyebrows raised, eyes wide open, the mouth almost closed, only a small gap between the '
         'lips.'),
    13: SHUT + ' Mouth closed, calm.',
    14: 'The eyebrow on the right side of the picture is raised high, a hint of a smile, lips closed.',
    15: 'Calm neutral face, no smile, the lips slightly parted, the upper teeth just visible.',
    16: 'She looks straight at the viewer, the lips slightly parted and pushed forward as if about to speak.',
    17: ('She looks up at the ceiling without moving her head: in both eyes the iris is at the top, half hidden under '
         'the upper lid, with much white below it.'),
    18: LOOK.format('right', 'left'),
    19: LOOK.format('left', 'right'),
    20: ('She looks down without moving her head: the upper lids are lowered far, in both eyes the iris is at the '
         'bottom, resting on the lower lid.'),
    21: ('She bites her lower lip: two upper front teeth rest visibly on the middle of the lower lip, which is '
         'drawn in under them; a shy little smile.'),
    22: ('She says a long "ah" as at the doctor: the mouth open and round, about as high as the nose is wide, the '
         'upper teeth just visible, cheeks and eyebrows relaxed, no smile, no scream; the chin stays short.'),
    23: 'Her mouth is half open as if speaking, upper teeth visible.',
    24: 'Her lips form a small round O.',
    34: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    40: 'She smiles softly and warmly, the lips stay fully closed, no teeth visible.',
    41: 'She smiles broadly with visible upper teeth.',
    42: ('She is at a loss and helpless: the inner ends of the eyebrows drawn up and together, the forehead smooth '
         'without wrinkles, a questioning look at the viewer, lips closed with the corners of the mouth pulled '
         'down. Not angry.'),
    43: ('She is indignant and offended: head held upright, one eyebrow sharply raised, the other drawn down, a hard '
         'reproachful look at the viewer, nostrils slightly flared, lips pressed tightly together.'),
    44: 'She is worried and astonished: inner eyebrows raised, lips form a small O.',
    45: ('She is embarrassed and tense: an uneasy forced grin with clenched teeth, the inner ends of the eyebrows '
         'raised and drawn together, worried open eyes. Not happy.'),
    46: ('She is tipsy and dazed, funny, not sad: both eyebrows raised very high in round arches, the eye on the left '
         'side wide open, the eye on the right side half closed by a heavy drooping lid, rosy cheeks and nose, the '
         'closed lips pushed far to the left side in a silly crooked pout.'),
    47: 'She is sad and close to tears: inner eyebrows raised, lower lip pushed up, corners of the mouth turned down.',
    48: ('She has just tricked somebody and enjoys it: a sly crooked smirk with closed lips, the mouth corner on the '
         'right side of the picture pulled up, eyes open and bright, looking straight at the viewer; the eyebrow on '
         'the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left side is '
         'low.'),
    49: ('She calls for help in despair, ' + AS_MODEL + ': the inner ends of the eyebrows drawn up and together, '
         'both eyes wide open with fear and pleading, looking at the viewer, the mouth open in a desperate call, '
         'higher than wide, the corners of the mouth not pulled up. Not a smile, not a laugh, no cheer, no anger. Her '
         'cheeks are dry, no tears. Her skin is as clean and smooth as in image 1.'),
    50: 'She laughs in delight: eyes wide open, mouth very wide open with visible upper teeth.',
    51: 'She is sceptical: eyes narrowed, eyebrows drawn together, mouth closed.',
    52: ('She doubts what she hears and looks straight at the viewer, both irises in the middle of the eyes: the '
         'eyebrow on the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left '
         'side is pressed down low, mouth closed and a little crooked.'),
    53: 'She strains with effort: eyebrows drawn low and together, eyes narrowed, the lips pressed inwards.',
    54: ('She pushes with all her might against something heavy that does not move: the eyebrows drawn hard down and '
         'together with a short crease between them, the eyes squeezed to narrow slits, the teeth clenched and visible '
         'between tense lips pulled wide, the jaw tight, the nose slightly wrinkled. Natural skin colour, dry skin. No '
         'tears, no sweat, not sad, no smile.'),
    56: ('She calls out loudly and heartily to a friend across the street: lively open eyes that look at the viewer, '
         'both eyebrows raised a little, the mouth wide open in a loud, friendly call, higher than wide, the upper '
         'teeth visible. Not frightened, not angry, no laugh, no wrinkles on the forehead.'),
}
TURNED = {
    25: QUARTER.format('left'),
    26: QUARTER.format('right'),
    27: QUARTER.format('left'),
    28: QUARTER.format('right'),
    29: QUARTER.format('left'),
}
MIRRORED = {18: 19, 26: 27, 28: 29}  # Qwen glances and turns well to the left only
# eyes and mouth (x, y) in the 708x948 pictures of the paintings 01, 13 and BACK, and where they lie in tilted frames
MARKS = {1: ((230, 435), (460, 435), (349, 671)), 13: ((240, 443), (479, 443), (345, 665)),
         BACK: ((242, 259), (462, 259), (354, 374)), 35: ((264, 450), (466, 516), (286, 700)),
         4: ((204, 540), (390, 465), (366, 708)), 37: ((180, 480), (384, 414), (360, 666)),
         38: ((204, 402), (372, 342), (330, 504))}
# painted from another finished frame, which is first laid on the original's MARKS: frame, words
POSED = {
    4: (13, 'She sleeps deeply, the face relaxed, mouth closed. ' + SHUT),
    30: (1, 'She looks down on the viewer, proud and haughty. The camera stands lower than her face, at the height '
            'of her collarbone, and points up at her: the underside of the chin and the nostrils are visible, the '
            'throat is long. She wears one single headband that lies close on her hair; nothing above the head. '
            'Her light blue eyes look down over the cheeks straight into the camera, eyebrows slightly raised, '
            'mouth closed, no smile.'),
    31: (1, ABOVE + 'Her light blue eyes look up at the viewer from under lowered eyebrows, a dark serious look, mouth '
            'closed, no smile.'),
    33: (1, ABOVE + 'She looks down at the ground: the upper lids are lowered far, only the lashes show, '
            'mouth closed.'),
    35: (1, 'She flinches in sudden alarm and jerks her head aside to dodge a blow: both eyebrows shoot up high in '
            'fright, both eyes are torn wide open, white shows above the irises, she looks at the viewer, the mouth '
            'open in a sharp gasp, dark inside. Her eyebrows stay soft and as slim as in image 1. Frightened, not '
            'questioning.'),
    BACK: (1, 'She throws her head far back. The camera stands far below her face, at the height of her chest, and '
               'points up at her: the underside of the chin and jaw, both nostrils and the long throat are visible, '
               'the forehead is short. The head stays in the middle of the picture, both ears are fully visible. She '
               'wears one single headband that lies close on her hair. Her eyes are narrow, her mouth is open with '
               'visible upper teeth, natural pale cheeks without blush.'),
    32: (BACK, 'Her mouth is closed, calm and serious; her light blue eyes look up. No teeth visible.'),
    37: (1, 'She has been hit and suffers: tired light blue eyes, eyebrows drawn together in pain, lips parted.'),
    38: (BACK, 'She has been hit hard: both eyes half open with visible light blue irises, tired, the mouth only a '
               'little open in pain, a small drop of blood below the corner of the mouth.'),
    39: (38, 'She has been beaten half dead, in pain and exhausted, not pleasure: eyebrows drawn together, a '
             'large dark red and violet bruise all around the swollen eye on the right side of the picture, blood '
             'runs from a cut below that eye in thin lines down the cheek to the jaw, a second red bruise with '
             'scratches on the cheek on the left side of the picture, a little blood at the corner of the mouth, '
             'the jaw slack, the lips a little apart, the upper teeth visible. The rest of her skin keeps its '
             'natural colour. ' + SHUT),
    55: (BACK, 'She laughs loudly with wide open mouth and visible upper teeth, cheeks raised. ' + SHUT),
}
POSE = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly '
        'as in image 1: the same woman, the same tilt of the head and the same angle of view, the same position and '
        'size, the same face, skin, golden blonde hair, evenly blonde without dark strands, the golden headband, '
        'the same long pointed elf ears with bare ear lobes, no earrings, the same light, the same flat grey '
        'background. Natural skin with fine pores, no painting, no make-up.')
TURN = ('A real photograph. Turn the head of the woman in image 1 slightly: {0} It is the same woman as in image 1: '
        'the same delicate face, light blue eyes, brown slanting eyebrows, skin, straight golden blonde hair, '
        'golden headband, the same long pointed elf ears with bare ear lobes, no earrings, the same light, the same '
        'size of the head in the picture, the same flat grey background. Natural skin with fine pores, no painting, '
        'no make-up.')
EDIT = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly '
        'as in image 1: the same woman, the same frontal head position, size and outline, the same delicate face, '
        'skin, light blue eyes, brown slanting eyebrows, the same long pointed elf ears of the same shape and size '
        'with bare ear lobes, no earrings, straight golden blonde hair tucked behind the ears, golden headband, the '
        'same light, the same flat grey background. Natural skin with fine pores, no painting, no make-up.')
