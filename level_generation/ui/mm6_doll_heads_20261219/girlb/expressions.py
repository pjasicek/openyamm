"""girlb's portrait in words for portrait_paint.py, portrait_frames.py (master: prompts/portrait_girlb.txt, head seed
1, painting seed 4)."""
ORIGINALS = 'fad3ac9608'  # a commit with the painted frames
SKIN = {8: 0.5}  # poisoned: share of her own skin colour in the painting's tint
PLACED = (4, 38, 39)  # painted from a laid frame: cut where they were painted
TILT = (31, 33, 35, 55)  # posed frames whose angle of view changes
PEEK = 1  # frame 36 is this frame sinking out of the picture
SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
LOOK = ('Only her eyeballs move, she glances out of the corner of her eyes to the {0} edge of the picture: both hazel '
        'irises sit in the {0} corners of the eyes, the white shows on the {1} side of them. Her head does not turn at '
        'all: the nose, mouth and chin still point straight into the camera, both earrings stay visible.')
QUARTER = ('Her head is turned only slightly, about twenty-five degrees, to the {0} side of the picture; the face '
           'stays broad and in the middle, both cheeks are visible, and black hair falls down on both sides of the '
           'face, also beside the cheek on the {0}. Her eyes look straight into the camera, {1}, mouth closed.')
STILL = {
    2: ('She is cursed and disgusted: the eyes squeezed to narrow slits, the nose wrinkled, eyebrows pressed down, the '
        'upper lip pulled up, clenched teeth visible in a grimace.'),
    3: ('She is weak and exhausted: the inner ends of the eyebrows raised, heavy half lowered lids over hazel irises '
        'that look at the viewer, the mouth a little open and slack.'),
    5: 'She is afraid: eyebrows raised, eyes wide open, the mouth open in a round O.',
    6: ('She is drunk: the skin of nose and cheeks only a little rosy, natural, no red nose; heavy half closed eyelids '
        'with the hazel irises visible, a crooked cheeky grin with visible teeth pulled to the right side of the '
        'picture, one eyebrow higher than the other, two thin loose strands of black hair at the cheek.'),
    7: ('She has gone mad: she stares with unnaturally wide open eyes, white visible all around the dark hazel irises, '
        'the irises pointing in slightly different directions, one eyebrow much higher than the other, the mouth open '
        'and crooked, the tongue hanging out to the right side of the picture.'),
    8: ('She is poisoned: pale sallow skin with only a faint greyish olive tint, still skin coloured, darker '
        'shadows around the tired half open eyes, hazel irises, eyebrows low, pale closed lips with the corners '
        'pulled down. The hair stays black.'),
    9: ('She is ill with fever: reddish blotchy skin with a light film of sweat, reddish brown shadows under the tired '
        'half open hazel eyes, dry parted lips with the upper teeth just visible. Five small flat matte red sores like '
        'big pimples in the whole face: two on the forehead, one on each cheek, one on the chin; no other spots, no '
        'drops, no blood. Hair, circlet and the size of the head exactly as in image 1.'),
    10: 'She is startled and stiff: eyebrows raised, eyes wide open, the mouth a little open.',
    13: SHUT + ' Mouth closed, calm.',
    14: ('She is suddenly attentive: both eyebrows clearly raised in high arches, eyes open wide and alert with the '
         'hazel irises fully visible, looking straight at the viewer, the lips just parted as if about to ask '
         'something, no smile.'),
    15: 'She is thoughtful: a small crease between the eyebrows, calm serious mouth, the lips just parted.',
    16: 'A sceptical hint of a smile: the closed mouth is pulled a little to the right side of the picture.',
    17: ('Only her eyeballs move, she glances straight up: both hazel irises sit in the middle at the top of the eyes, '
         'their upper half hidden under the upper lids, white shows below them. The fringe stays parted above the '
         'forehead as in image 1, the head does not move.'),
    18: LOOK.format('right', 'left'),
    19: LOOK.format('left', 'right'),
    20: ('She looks down without moving her head: the upper lids are lowered far, in both eyes the iris is at the '
         'bottom, resting on the lower lid.'),
    21: ('She bites her lower lip, unsure and thoughtful: the lower lip is drawn in under the edges of the two upper '
         'front teeth, so that only the upper lip and a narrow edge of the teeth on the lower lip are visible, the '
         'mouth closed and narrow, the chin a little tense, eyebrows slightly raised. No smile.'),
    22: ('She says a long calm "ah": the mouth open and round, only half as wide as in a shout, the lips relaxed, the '
         'upper teeth just visible, eyes open, cheeks relaxed, no smile, no shout.'),
    23: 'Her mouth is half open as if speaking in a friendly way, upper teeth visible.',
    24: ('She says a short "oh": the lips pushed forward and rounded, between them a small round dark opening, no '
         'teeth visible.'),
    34: 'She is surprised: eyebrows raised, eyes open, the mouth open in a round O.',
    40: 'She smiles softly and warmly, the lips stay fully closed, no teeth visible.',
    41: 'She smiles broadly and friendly with visible upper teeth.',
    42: ('She is displeased: eyebrows drawn together with a deep crease between them, a stern look at the viewer, lips '
         'closed, the corners of the mouth pulled down.'),
    43: ('She is disgusted and angry: eyebrows drawn down, the eye on the right side of the picture narrowed, the nose '
         'wrinkled, the mouth crooked, on the right side pulled up so that the clenched teeth show.'),
    44: ('She is outraged: both eyebrows lowered in the middle, a hard look at the viewer, the mouth half open, the '
         'upper lip pulled up a little so that the upper front teeth show, the corners of the mouth pulled down. She '
         'does not shout.'),
    45: ('She is amused and does not want to show it: the closed lips pressed together and pulled to the right side of '
         'the picture in a small lopsided smile with a dimple on that cheek only, the other mouth corner stays '
         'straight; both eyebrows raised.'),
    46: ('She does not believe a word: the eyebrow on the right side of the picture is pulled up very high in a strong '
         'arch, the other one stays low, the mouth a little open and clearly pulled askew to the left side of the '
         'picture.'),
    47: ('She weeps silently: inner ends of the eyebrows drawn up, moist slightly pink eyes with a wet shine along the '
         'lower lids, the skin of the cheeks below the eyes damp with a soft wet shine, one small thin natural tear '
         'just below each eye on its way down, lips closed with the corners pulled down. No thick lines, no hanging '
         'drops, no beads.'),
    48: ('She has just tricked somebody and enjoys it: a sly crooked smirk with closed lips, the mouth corner on the '
         'right side of the picture pulled up, eyes open and bright, looking straight at the viewer; the eyebrow on '
         'the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left side is '
         'low.'),
    49: ('She is astonished and indignant and calls out "hey!" to the viewer: the mouth open round like an O, the '
         'corners of the mouth not pulled up, only the edges of the teeth visible, smooth nose, eyes open, the eyebrow '
         'on the right side of the picture raised in an arch, the other one a little lower. She does not laugh, smile '
         'or scream.'),
    50: ('She is overjoyed and amazed: eyes open wide with complete round hazel irises and black pupils looking at the '
         'viewer, eyebrows raised high, the jaw dropped, the mouth open tall and wide, the upper teeth visible, the '
         'corners of the mouth pulled up.'),
    51: ('She is angry: eyebrows drawn low and together with a crease between them, a piercing look at the viewer, '
         'lips pressed together.'),
    52: ('She looks at the viewer with cool contempt: the forehead completely smooth, no crease between the eyebrows, '
         'heavy half lowered lids over hazel irises, the eyebrow on the right side of the picture raised high in an '
         'arch, the closed lips curled in disdain at one corner.'),
    53: ('She is furious: eyebrows drawn very low and together, deep creases above the nose, eyes narrowed, the nose '
         'wrinkled, the mouth nearly closed, the lips tense and only a finger wide apart, the corners pulled down. '
         'She does not shout.'),
    54: ('She strains with all her might: flushed face damp with sweat, eyebrows drawn low and together, eyes '
         'narrowed, the clenched teeth bared, the tendons of the neck standing out.'),
}
TURNED = {
    25: QUARTER.format('left', 'questioning, both eyebrows a little raised'),
    26: QUARTER.format('right', 'questioning, both eyebrows a little raised'),
    27: QUARTER.format('left', 'sceptical, the eyebrow on the left side raised high'),
    28: QUARTER.format('right', 'sceptical, the eyebrow on the right side raised high'),
    29: QUARTER.format('left', 'calm and attentive'),
    39: ('She has been beaten unconscious: her head has sunk far back and is turned to the left side of the picture, '
         'a three-quarter view from below: the nose points to the upper left, the jaw and the throat are in front, the '
         'far cheek is hidden. Her face shows pain and exhaustion, not pleasure: eyebrows drawn together, eyelids '
         'swollen and shut, pale dirty skin, a dark bruise around the eye, two bleeding scratches on the cheek, the '
         'jaw slack, the dry lips only a little apart, a thin trickle of blood from the corner of the mouth. Black '
         'hair fallen back, wet and dishevelled.'),
}
MIRRORED = {18: 19, 26: 25, 28: 27}  # Qwen glances and turns well to the left only
# eyes and mouth (x, y) in the 708x948 pictures of the paintings 01, 13 and 35, and in the originals of
# tilted frames
MARKS = {1: ((231, 426), (447, 422), (346, 666)), 13: ((231, 426), (447, 422), (346, 666)),
         35: ((240, 326), (457, 326), (353, 508)),
         4: ((200, 591), (400, 499), (394, 754)), 37: ((148, 369), (379, 329), (277, 563)),
         38: ((129, 422), (360, 351), (262, 576)),
         55: ((252, 234), (435, 234), (348, 405)), 56: ((194, 339), (425, 314), (317, 533))}
# painted from another finished frame, which is first laid on the original's MARKS: frame, words
POSED = {
    35: (1, 'Her head is tilted back only a little and upright, not to the side, the eyes on a level line. The camera '
            'stands a little lower than her chin and points up at her: the nostrils and a narrow strip of the '
            'underside of the chin are visible. Her hazel eyes look at the viewer, the lips a little parted.'),
    31: (1, 'Her head is bowed forward a little and upright, not to the side; the camera stands a little higher than '
            'her forehead, so more of the crown shows and the chin is closer to the neck, the neck stays visible. She '
            'looks up at the viewer from under lowered eyebrows, threatening, mouth closed.'),
    33: (1, 'Her head is bowed forward a little and upright, not to the side; the camera stands a little higher than '
            'her forehead, so more of the crown shows and the chin is closer to the neck, the neck stays visible. She '
            'looks down, the upper lids lowered far, eyebrows calm, mouth closed.'),
    55: (1, 'She laughs loudly with wide open mouth and visible upper teeth, cheeks raised, the eyes squeezed shut. '
            'Her head is thrown back and upright, not to the side. The camera stands lower than her face, at the '
            'height of her collarbone, and points up at her: nostrils, the underside of the chin and the long throat '
            'are visible. She wears one single circlet that lies close on the hair of her fringe and touches it '
            'everywhere; nothing above the head.'),
    4: (13, 'She sleeps, her face relaxed, mouth closed. ' + SHUT),
    30: (35, 'Her eyes are open a little wider, attentive, both hazel irises look straight at the viewer, eyebrows '
             'raised, the lips just parted. The head stays tilted back.'),
    32: (35, 'Her hazel eyes look up to the ceiling, the irises at the top of the eyes; the lips a little parted.'),
    37: (35, 'She has been hit: a tired pained look upwards, eyebrows drawn together, lips parted.'),
    38: (35, 'She has been hit hard: dazed half open eyes, a dark bruise under the eye on the right side of the '
             'picture, a small scratch on that cheek, a few loose strands of black hair in the face, the mouth a '
             'little open in pain.'),
    56: (35, 'She shouts with joy: hazel eyes open, looking up, mouth very wide open with visible upper teeth.'),
}
HAIR = ('smooth natural deep black chin-length bob with the uneven fringe over the forehead, thin golden circlet with '
        'the oval golden stone in the middle and long golden drop earrings')
LIGHT = 'Natural matte skin with fine pores, no painting, no 3D render, no plastic skin.'
POSE = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same tilt of the head and the same angle of view, the same position and '
        'size, the same face, skin, ' + HAIR + ', the same light, the same flat grey background. ' + LIGHT)
TURN = ('A real photograph. Turn the head of the woman in image 1 slightly: {0} It is the same woman as in image 1: '
        'the same oval face, warm tanned skin, red lips, ' + HAIR + ', the same light, the same size of the head in '
        'the picture, the same flat grey background. ' + LIGHT)
EDIT = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same frontal head position, size and outline, the same face, skin, hazel '
        'brown eyes, ' + HAIR + ', the same light, the same flat grey background. ' + LIGHT)
SWAP = ('A real photograph: replace the painted woman in image 1 by the real woman of image 2. {0} Keep from image 1 '
        'exactly the turn and tilt of the head, its size and position, the expression, the direction of the gaze and '
        'the outline of the cut-out head on the grey background. She is exactly the woman of image 2: oval face, warm '
        'lightly tanned skin with fine pores, hazel brown eyes, natural dark eyebrows, full red lips, ' + HAIR + '. No '
        'curls, no blue hair. Soft even daylight. No painting, no airbrush, no drawn lines. The flat grey background '
        'unchanged. ' + LIGHT)
