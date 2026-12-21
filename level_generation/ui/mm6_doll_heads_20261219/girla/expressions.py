"""girla's portrait in words for portrait_paint.py, portrait_frames.py (master: prompts/portrait_girla.txt, head seed
22, painting seed 1)."""
ORIGINALS = '4e7d6c5309'  # the commit with the painted frames
SKIN = {8: 0.42}  # poisoned: share of her own skin colour in the painting's tint (the user: less)
PLACED = (4, 37, 38, 39)  # painted from a laid frame: cut where they were painted
TILT = (30,)  # posed frames whose angle of view changes
PEEK = 10  # frame 36 is this frame sinking out of the picture
SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
LOOK = ('Only her eyeballs move, she glances out of the corner of her eyes to the {0} edge of the picture: both hazel '
        'irises sit in the {0} corners of the eyes, the white shows on the {1} side of them. Her head does not turn at '
        'all: the nose, mouth and chin still point straight into the camera, both ears and both earrings stay '
        'visible.')
QUARTER = ('Her head is turned only slightly, about twenty-five degrees, to the {0} side of the picture; the face '
           'stays broad and in the middle, both cheeks are visible, and blonde hair falls down on both sides of the '
           'face, also beside the cheek on the {0}. Her eyes look straight into the camera with a questioning, '
           'sceptical expression: the eyebrow on the {0} side is raised high in an arch, the other one is lowered, '
           'mouth closed.')
STILL = {
    2: 'She laughs heartily with a broad smile, both rows of teeth visible, cheeks raised, eyes slightly narrowed.',
    3: ('She is weary and a little bored: smooth forehead without any frown, eyebrows raised a little, heavy half '
        'lowered lids over hazel irises that look at the viewer, lips slightly parted.'),
    5: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    6: ('She has gone mad: she stares at the viewer with unnaturally wide open eyes, in the middle of each eye a '
        'dark hazel brown iris with a black pupil, white visible around it, one eyebrow much higher than the other, a '
        'crooked insane grin pulled to one side with bared teeth, a thread of drool running from the corner of the '
        'mouth over the chin.'),
    7: 'She is wildly delighted: eyes very wide open, eyebrows high, a very wide open laughing mouth with teeth.',
    8: ('She is poisoned and sick: her skin has a pale olive green tint with natural light and shade, slightly darker '
        'green around the tired half open eyes, no black make-up, hazel irises, lips pale and parted, the upper teeth '
        'visible. The hair stays blonde.'),
    9: ('She is ill with fever: flushed reddish blotchy skin with a light film of sweat, reddish brown shadows under '
        'the tired half open hazel eyes, dry parted lips with the upper teeth just visible, a few damp strands of '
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
    21: 'She bites her lower lip a little with a slight smile.',
    22: ('She speaks a loud long "ah" to the viewer: the jaw dropped, the mouth open and rather tall and round, the '
         'upper teeth just visible, cheeks relaxed, no smile, no laugh.'),
    23: 'Her mouth is half open as if speaking, upper teeth visible.',
    24: 'Her lips form a small round O.',
    34: 'She is startled: eyebrows raised, eyes open, the mouth open in a round O.',
    40: 'She smiles softly and warmly, the lips stay fully closed, no teeth visible.',
    41: 'She smiles broadly with visible upper teeth.',
    42: ('She is at a loss and helpless: the inner ends of the eyebrows drawn up and together, a furrowed forehead, a '
         'questioning look at the viewer, lips closed with the corners of the mouth pulled down. Not angry.'),
    43: ('She is indignant and offended: head held upright, one eyebrow sharply raised, the other drawn down, a hard '
         'reproachful look at the viewer, nostrils slightly flared, lips pressed tightly together.'),
    44: 'She is worried and astonished: inner eyebrows raised, lips form a small O.',
    45: ('She is embarrassed and tense: an uneasy forced grin with clenched teeth, the inner ends of the eyebrows '
         'raised and drawn together, worried open eyes. Not happy.'),
    46: ('She is puzzled and tipsy: both eyebrows raised very high, the left eye wide open, the right eye open but '
         'with a heavier lid, both hazel irises visible, the closed mouth twisted and pushed to the left side.'),
    47: 'She is sad and close to tears: inner eyebrows raised, lower lip pushed up, corners of the mouth turned down.',
    48: ('She has just tricked somebody and enjoys it: a sly crooked smirk with closed lips, the mouth corner on the '
         'right side of the picture pulled up, eyes open and bright, looking straight at the viewer; the eyebrow on '
         'the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left side is '
         'low.'),
    49: 'She cheers: eyebrows raised, mouth very wide open with visible teeth.',
    50: 'She laughs in delight: eyes wide open, mouth very wide open with visible upper teeth.',
    51: 'She is sceptical: eyes narrowed, eyebrows drawn together, mouth closed.',
    52: ('She doubts what she hears and looks straight at the viewer, both irises in the middle of the eyes: the '
         'eyebrow on the right side of the picture is pulled up very high in a strong arch, the eyebrow on the left '
         'side is pressed down low, mouth closed and a little crooked.'),
    53: 'She strains with effort: eyebrows drawn low and together, eyes narrowed, the lips pressed inwards.',
    54: ('She strains with all her might and is close to tears: natural skin colour with flushed rosy cheeks, damp '
         'with sweat, inner ends of the eyebrows drawn together and up, furrowed forehead, narrowed eyes, the lips '
         'closed and pressed, the corners of the mouth pulled far down, no teeth visible.'),
}
TURNED = {
    25: QUARTER.format('left'),
    26: QUARTER.format('right'),
    27: QUARTER.format('left'),
    28: QUARTER.format('right'),
    29: QUARTER.format('left'),
    31: ('Her head is bowed forward, seen slightly from above, much of the crown shows; she looks up at the viewer '
         'from under lowered eyebrows, mouth closed.'),
    33: ('Her head is bowed forward, seen slightly from above, much of the crown shows; she looks down, the upper '
         'lids lowered far, mouth closed.'),
    35: ('Her head is thrown far back, seen from below: nostrils, underside of the chin and the throat show; eyes '
         'narrow, mouth open with visible upper teeth.'),
}
MIRRORED = {18: 19, 26: 27, 28: 29}  # Qwen glances and turns well to the left only
# eyes and mouth (x, y) in the 708x948 pictures of the paintings 01 and 35, and in the originals of tilted frames
MARKS = {1: ((246, 405), (456, 402), (354, 627)), 13: ((246, 405), (456, 402), (354, 627)),
         35: ((234, 276), (468, 276), (366, 381)),
         4: ((204, 540), (390, 465), (366, 708)), 37: ((180, 480), (384, 414), (360, 666)),
         39: ((204, 402), (372, 342), (330, 504))}
# painted from another finished frame, which is first laid on the original's MARKS: frame, words
POSED = {
    30: (1, 'She looks down on the viewer, proud and haughty. The camera stands lower than her face, at the height of '
            'her collarbone, and points up at her: the underside of the chin and the nostrils are visible, the throat '
            'is long. She wears one single headband that lies close on her hair; nothing above the head. Her hazel '
            'eyes look down over the cheeks straight into the camera, eyebrows slightly raised, mouth closed, no '
            'smile.'),
    32: (35, 'Her mouth is closed, calm and serious; her hazel eyes look up. No teeth visible.'),
    37: (1, 'She has been hit and suffers: tired hazel eyes, eyebrows drawn together in pain, lips parted.'),
    38: (39, 'She has been hit hard: both eyes half open with visible hazel irises, tired, the mouth only a little '
             'open in pain, a small drop of blood below the corner of the mouth.'),
    39: (35, 'She collapses: mouth open. ' + SHUT),
    55: (35, 'She laughs loudly with wide open mouth and visible upper teeth, cheeks raised. ' + SHUT),
    56: (35, 'She screams: eyes wide open, eyebrows drawn together, mouth very wide open.'),
}
POSE = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same tilt of the head and the same angle of view, the same position and '
        'size, the same face, skin, golden blonde hair, evenly blonde without dark strands, the golden headband, the '
        'same light, the same flat grey background. Natural skin with fine pores, no painting, no make-up.')
TURN = ('A real photograph. Turn the head of the woman in image 1 slightly: {0} It is the same woman as in image 1: '
        'the same slim narrow face, skin, straight golden blonde hair, golden headband, pearl earrings, the same '
        'light, the same size of the head in the picture, the same flat grey background. Natural skin with fine '
        'pores, no painting, no make-up.')
EDIT = ('A real photograph. Change only the expression of the woman in image 1: {0} Everything else stays exactly as '
        'in image 1: the same woman, the same frontal head position, size and outline, the same narrow face, skin, '
        'hazel brown eyes, straight golden blonde hair tucked behind the ears, golden headband and pearl earrings, '
        'the same light, the same flat grey background. Natural skin with fine pores, no painting, no make-up.')
SWAP = ('A real photograph: replace the painted woman in image 1 by the real woman of image 2. {0} Keep from image 1 '
        'exactly the turn and tilt of the head, its size and position, the expression, the direction of the gaze and '
        'the outline of the cut-out head on the grey background. She is exactly the woman of image 2: slim narrow oval '
        'face, slim jaw, fair rosy skin with fine pores, hazel eyes without make-up, light brown eyebrows, pale rose '
        'lips, smooth straight light golden blonde hair parted in the middle and tucked behind the ears, narrow golden '
        'headband, earrings of pearls and gold. Soft even daylight. No painting, no airbrush, no drawn lines. The flat '
        'grey background unchanged.')
