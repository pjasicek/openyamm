"""girlc's portrait in words for portrait_paint.py, portrait_frames.py (master: prompts/portrait_girlc.txt, head seed 4,
painting seed 3, then prompts/portrait_girlc_hair.txt and prompts/portrait_girlc_choker.txt)."""
ORIGINALS = '114fa10f35'  # a commit with the painted frames
SKIN = {}
PLACED = (4, 11, 37, 38, 39, 51, 56)  # painted from a laid frame: cut where they were painted
HOME = (30, 31, 32, 33, 35, 55)  # posed frames whose shoulders stay where the master has them
TILT = (31, 32, 35, 55)  # posed frames whose angle of view changes
NECK = (0.95, 38)  # size and lift of the head in the oval: the long neck and the choker fit in
LOOSE = True  # loose hair with gaps at the rim
NECKLACE = 129  # row of the original's beads in frame 12
PEEK = 10  # frame 36 is this frame sinking out of the picture
SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
LOOK = ('Only her eyeballs move, she glances out of the corner of her eyes to the {0} edge of the picture: both grey '
        'irises sit in the {0} corners of the eyes, the white shows on the {1} side of them. Her head does not turn at '
        'all: the nose, mouth and chin still point straight into the camera, both earrings stay visible.')
QUARTER = ('Her head is turned only slightly, about twenty-five degrees, to the {0} side of the picture; the face '
           'stays broad and in the middle, both cheeks are visible, the auburn hair falls down behind the ears on '
           'both sides. Her eyes look straight into the camera, {1}, mouth closed.')
BLENDED = (16, 43, 52)  # put together by girlc/blend.py, it also finishes 30, 39 and 51
STILL = {
    16: '', 43: '', 52: '',
    2: ('She is cursed and disgusted: eyebrows pressed down and together, the nose wrinkled, eyes narrowed, the upper '
        'lip pulled up, clenched teeth visible in a grimace.'),
    3: ('She is weak and exhausted: heavy half lowered lids over grey irises that look at the viewer, the inner ends '
        'of the eyebrows raised a little, the mouth slack and a little open.'),
    5: 'She is afraid: eyebrows raised high, wrinkles in the forehead, eyes wide open, the mouth open in a round O.',
    6: ('She is drunk and winks clumsily with one eye: the eye on the right side of the picture is squeezed shut, the '
        'eye on the left side is open with a heavy lid, its grey iris looks at the viewer, that eyebrow raised; cheeks '
        'only a little rosy, no red nose, a crooked cheeky grin pulled to the right side of the picture with the upper '
        'teeth visible.'),
    7: ('She has gone mad: she stares with wide open eyes, white visible all around the grey irises, one eyebrow much '
        'higher than the other, clenched teeth bared in a crooked grimace pulled far to the right side of the '
        'picture.'),
    8: ('She is poisoned and feels sick: pale sallow skin with only a very faint olive tint, still clearly skin '
        'coloured, light brownish shadows under the tired eyes, no black around the eyes, no make-up, eyebrows drawn '
        'together and up in the middle, a furrowed forehead, pale closed lips with the corners pulled down. The hair '
        'stays auburn.'),
    9: ('She is ill with fever: pale skin, reddish cheeks and nose, a light film of sweat, reddish brown shadows under '
        'the tired half open eyes, dry cracked parted lips, the corners of the mouth pulled down. Only six small '
        'inflamed pimples of different sizes in the whole face, dull red with a soft reddened area around them: two on '
        'the forehead, one on the left cheek, two on the right cheek, one on the chin. The rest of the skin has no '
        'spots at all. No discs, no beads, no drops, no blood.'),
    10: 'She is startled and stiff: eyebrows raised, eyes wide open and round, the mouth closed and tense, no smile.',
    13: SHUT + ' Mouth closed, calm.',
    14: 'She looks attentive and awake: eyebrows gently raised, eyes naturally open, lips closed, no smile.',
    15: ('She is not convinced and pulls a face: the closed lips are pushed out like a pout and the whole mouth is '
         'shifted sideways far to the right side of the picture, away from the middle below the nose, a deep fold in '
         'that cheek, one eyebrow raised.'),
    17: ('She looks up at something a little above the camera, with interest: the upper lids and eyebrows are lifted a '
         'little, the grey irises are in the upper half of the eyes and partly covered by the upper lids, the lower '
         'lids are relaxed. The head does not move, mouth closed.'),
    18: LOOK.format('right', 'left'),
    19: LOOK.format('left', 'right'),
    20: ('She looks down without moving her head: the upper lids are lowered far, in both eyes the iris is at the '
         'bottom, resting on the lower lid.'),
    21: ('She presses her lips together hard: both lips are rolled inwards between the teeth, so that almost no red of '
         'the lips is visible, only a thin straight line, small folds beside the mouth, the chin tense. No teeth '
         'visible, no smile.'),
    22: ('She says a long calm "ah": the mouth open and round, the lips relaxed, the upper teeth just visible, eyes '
         'open, cheeks relaxed, no smile, no shout.'),
    23: 'Her mouth is half open as if speaking in a friendly way, upper teeth visible.',
    24: ('She says a short "oh": the lips pushed forward and rounded, between them a small round dark opening, no '
         'teeth visible.'),
    34: 'She is surprised: eyebrows raised, eyes open wide, the mouth open in a round O.',
    40: 'She smiles softly and warmly, the lips stay fully closed, no teeth visible.',
    41: 'She smiles broadly and happily with both cheeks raised and visible upper teeth.',
    42: ('She is worried and sad: the inner ends of the eyebrows drawn together and up, a furrowed forehead, lips '
         'closed, the corners of the mouth pulled down. Not angry.'),
    44: ('She is amazed: both eyebrows raised high, wrinkles in the forehead, eyes wide open, the lips pushed forward '
         'with a small round opening as if whistling.'),
    45: ('She smirks with one side of the mouth only: the mouth corner on the right side of the picture is pulled up '
         'and outwards with a deep dimple in that cheek, the other half of the mouth stays straight and flat, lips '
         'closed, the eyes a little narrowed.'),
    46: ('She does not believe her ears: both eyebrows raised very high, wrinkles in the forehead, eyes open, lips '
         'closed, one corner of the mouth pulled in.'),
    47: ('She weeps silently with closed eyes: ' + SHUT + ' The inner ends of the eyebrows drawn together and up, the '
         'skin of the cheeks below the eyes damp with a soft wet shine, one thin natural tear track on each cheek, '
         'lips closed with the corners pulled down. No thick lines, no hanging drops, no beads.'),
    48: ('She has just tricked somebody and enjoys it: a broad sly smirk with closed lips, both cheeks raised, eyes '
         'bright and a little narrowed, looking straight at the viewer; the eyebrow on the right side of the picture '
         'is raised high in an arch.'),
    49: ('She screams with rage: eyebrows drawn very low and together, the nose wrinkled, eyes narrowed, the mouth '
         'very wide open, both rows of teeth visible. She does not laugh.'),
    50: 'She laughs in delight: eyebrows raised, eyes open and shining, mouth wide open with visible upper teeth.',
    51: ('She doubts what she hears, not angry: a questioning sidelong look at the viewer with slightly narrowed eyes, '
         'the inner end of one eyebrow drawn up and the other eyebrow a little lower, a faint wrinkle on the forehead, '
         'the closed lips pressed together and one mouth corner pulled in, as if saying "really?".'),
    53: ('She is furious: eyebrows drawn very low and together, deep creases above the nose, the nose wrinkled, the '
         'mouth half open, the upper lip pulled up so that the teeth show. She does not shout.'),
    54: ('She strains with all her might: forehead, nose, cheeks and neck a little flushed, rosy from the effort, '
         'still natural skin colour, no red paint, skin damp with sweat, eyebrows drawn low and together, eyes '
         'narrowed, the clenched teeth bared, the tendons of the neck standing out.'),
}
TURNED = {
    25: QUARTER.format('left', 'questioning, both eyebrows a little raised'),
    26: QUARTER.format('right', 'questioning, both eyebrows a little raised'),
    27: QUARTER.format('left', 'sceptical, the eyebrow on the left side raised high'),
    28: QUARTER.format('right', 'sceptical, the eyebrow on the right side raised high'),
    29: QUARTER.format('left', 'calm and attentive'),
}
MIRRORED = {26: 25, 28: 27}  # Qwen turns well to the left only
# eyes and mouth (x, y) in the 708x948 pictures of the paintings 01, 13 and 35, and in the originals of tilted frames
MARKS = {1: ((262, 390), (453, 392), (357, 585)), 13: ((250, 405), (460, 405), (354, 595)),
         35: ((254, 302), (449, 302), (349, 450)), 4: ((205, 558), (391, 502), (352, 724)),
         37: ((207, 367), (389, 303), (333, 494)), 38: ((203, 352), (403, 293), (328, 467)),
         56: ((287, 336), (490, 367), (357, 551))}
# painted from another finished frame, which is first laid on the original's MARKS: frame, words
POSED = {
    4: (13, 'She sleeps, her face relaxed, mouth closed. ' + SHUT),
    11: (4, 'She is unconscious after a blow, eyebrows a little drawn together in pain, mouth closed. ' + SHUT + ' On '
            'the forehead above the eye on the right side of the picture she has a real bruise as in a medical '
            'photograph: blotchy dull purple and reddish brown under the skin, uneven, fading out softly at the edges, '
            'the pores stay visible. No blue paint.'),
    31: (1, 'Her head is bowed forward a little and upright, not to the side; the camera stands a little higher than '
            'her forehead, so more of the crown shows and the chin is closer to the neck, the neck stays visible. She '
            'looks up at the viewer from under lowered eyebrows, confident, mouth closed with a hint of a smile.'),
    33: (31, 'She looks straight at the viewer from under relaxed eyebrows, knowing and friendly, a soft smile with '
             'closed lips, both cheeks a little raised.'),
    35: (1, 'Her head is tilted back only a little and upright, not to the side, the eyes on a level line. The camera '
            'stands a little lower than her chin and points up at her: the nostrils and a narrow strip of the '
            'underside of the chin are visible. Her grey eyes look at the viewer, mouth closed.'),
    55: (1, 'She laughs loudly with wide open mouth and visible upper teeth, cheeks raised, the eyes open and looking '
            'up to the ceiling. Her head is thrown back and upright, not to the side. The camera stands lower than '
            'her face, at the height of her collarbone, and points up at her: nostrils, the underside of the chin and '
            'the long throat with the golden choker are visible.'),
    30: (35, 'Both grey irises look straight at the viewer from above, the eyebrows are raised a little, the eyes '
             'fully open, a proud look; mouth closed. The head stays tilted back exactly as in image 1: nostrils, the '
             'underside of the chin and the long throat visible.'),
    32: (35, 'Her head and hair stay exactly as they are, only her eyes move: her grey eyes look up to the ceiling, '
             'the irises at the top of the eyes; mouth closed.'),
    37: (35, 'She has been hit and is angry: eyebrows drawn low and together, the lips parted in pain, the upper teeth '
             'just visible. The cheekbone on the right side of the picture is a little swollen with a fresh bruise as '
             'in a medical photograph: faint, blotchy, reddish and dull purple under the unbroken skin, uneven, fading '
             'out softly over the whole cheek. No paint, no disc, no wound.'),
    38: (35, 'She has been hit hard and is dazed: ' + SHUT + ' Eyebrows drawn together in pain, the mouth a little '
             'open. The eye on the right side of the picture is swollen, around it and on the cheekbone a fresh bruise '
             'as in a medical photograph: blotchy, reddish and dull purple under the skin, uneven, fading out softly; '
             'a small cut on the cheekbone and a thin trickle of blood down the cheek. No make-up, no paint.'),
    39: (38, 'She has been beaten half dead, in pain and exhausted, not pleasure: eyebrows drawn together, both eyes '
             'shut, the bruise around the eye on the right side of the picture is darker and larger, more blood runs '
             'from the cut down that cheek, a second bruise at the jaw on the left side of the picture, a little blood '
             'at the corner of the mouth, the jaw slack, the mouth open, the upper teeth visible. Her skin keeps its '
             'natural colour. The head stays tilted as in image 1.'),
    56: (1, 'She calls out in despair: inner ends of the eyebrows drawn together and up, a furrowed forehead, eyes '
            'open, the mouth wide open with visible upper teeth. She does not laugh.'),
}
HAIR = ('dark reddish auburn hair combed back and swept to the right side of the picture, falling down behind the '
        'ears, earrings of pearls and gold and the narrow golden choker around the neck')
LIGHT = 'Natural matte skin with fine pores, no painting, no 3D render, no plastic skin.'
POSE = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same tilt of the head and the same angle of view, the same position and '
        'size, the same face, skin, ' + HAIR + ', the same light, the same flat grey background. ' + LIGHT)
TURN = ('A real photograph. Turn the head of the woman in image 1 slightly: {0} It is the same woman as in image 1: '
        'the same oval face, fair skin, rose lips, ' + HAIR + ', the same light, the same size of the head in '
        'the picture, the same flat grey background. ' + LIGHT)
EDIT = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same frontal head position, size and outline, the same face, skin, grey '
        'eyes, ' + HAIR + ', the same light, the same flat grey background. ' + LIGHT)
SWAP = ('A real photograph: replace the painted woman in image 1 by the real woman of image 2. {0} Keep from image 1 '
        'the turn and tilt of the head, its size and position. She is exactly the woman of image 2: oval face, fair '
        'skin with fine pores, grey eyes, natural dark brown eyebrows, rose lips, ' + HAIR + '. Soft even daylight. No '
        'painting, no airbrush, no drawn lines. The flat grey background unchanged. ' + LIGHT)
