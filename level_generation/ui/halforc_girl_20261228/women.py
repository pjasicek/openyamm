"""Six half-orc women after three of MM7's in words: writes prompts/woman_<n>.txt (a photograph in human colours).

1, 2 after the player character 7pc20 (npc7020), 3, 4 after npc0604, 5, 6 after npc0605. The green of the skin comes
afterwards from green.py: asked for an orc at once, Qwen gives a computer figure instead of a photograph. No tusks, only
pointed upper canines as in MM7, seen when the mouth is open.
"""
from pathlib import Path

BRAIDS = ('very dark brown, almost black, with a fringe of separate pointed strands on the forehead, the rest combed '
          'back '
          'behind the ears; at both sides of the neck many thin long braids fall down behind the ears')
TAIL = ('dark chestnut brown, smooth and shining, combed back tightly from the forehead over the whole head, without a '
        'parting and without a fringe, the high forehead is free; behind the neck a long ponytail hangs down')
AMBER, GREEN = 'light amber orange', 'light clear green'
WOMEN = {
    1: (BRAIDS, AMBER, 'a proud warrior of twenty-eight with a strong oval face, high cheekbones, a straight broad '
                       'nose '
                       'and full lips'),
    2: (BRAIDS, AMBER, 'a wild huntress of twenty-three with a heart-shaped face, a small chin, a short broad snub '
                       'nose, '
                       'full lips and large almond-shaped eyes'),
    3: (TAIL, GREEN, 'an elegant, self-confident woman of twenty-six with a slim oval face, very high cheekbones, a '
                     'slim '
                     'straight nose with a slightly raised tip, a wide mouth with full lips and a firm round chin'),
    4: (TAIL, GREEN, 'a bold woman of thirty with a long narrow face, hollow cheeks, a long fine nose, a wide mouth '
                     'and '
                     'narrow, watchful eyes'),
    5: (TAIL, AMBER, 'a cool beauty of twenty-five with a slim face, very high wide cheekbones, slightly hollow '
                     'cheeks, a '
                     'narrow chin, a fine straight nose, almond-shaped eyes and very full lips'),
    6: (TAIL, AMBER, 'a serious fighter of twenty-nine with an even angular face, a clear jaw, a straight nose, '
                     'deep-set '
                     'eyes and evenly full lips'),
}
PROMPT = (
    'A sharp real photograph, a frontal close-up portrait. Give the woman in the picture a new face, new hair and new '
    'eyes. She is {face}. An individual, real, natural and beautiful woman, clearly female, with a fierce and proud '
    'look. '
    'Her hair is {hair}. No headband. Her eyebrows are dark and slender, made of fine single hairs, low at the nose '
    'and '
    'rising in a straight slanting line towards the temples. Her eyes are {eyes}, a bright iris with a round black '
    'pupil. '
    'Her skin is light brown, one even tone from forehead to neck, real skin with fine pores and small natural '
    'irregularities. Keep from the picture exactly: the long pointed ears at both sides with their shape, size and '
    'place, the shape of the face, jaw and chin, the place and size of the head, the height of eyes, nose, mouth and '
    'chin '
    'and the plain grey background. Mouth closed, relaxed lips in their natural colour, no make-up, no eye shadow, no '
    'eyeliner. Straight look at the viewer. Soft even daylight. Taken with a portrait lens, unretouched. No painting, '
    'no '
    '3D render, no airbrush, no plastic skin, no drawn lines, no jewellery.')
Path('prompts').mkdir(exist_ok=True)
for n, (hair, eyes, face) in WOMEN.items():
    Path(f'prompts/woman_{n}.txt').write_text(PROMPT.format(face=face, hair=hair, eyes=eyes), encoding='utf-8')
