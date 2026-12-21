"""Paint girld's portrait frames with the recipe of the chosen frame 01 (s85_2: prompts/girld_face_soft.txt, seed 2,
denoise 0.85), only the words about the expression differ; moving only the colours (as face_frames.py does for girla)
did not look like her.
The frames in PHOTO came out like an airbrush drawing that way; they start from the original frame in s85_2's skin
colours (nNN.png) with the words of REAL, seed 1 and denoise 0.82.

usage: python face_paint.py <out dir> [frame ...] [--seed 2] [--denoise 0.85]   # writes q01.png ... q56.png (708x948)
"""
import subprocess
import sys
from pathlib import Path

SHUT = 'Both eyes are completely closed, the lids fully down, no iris visible.'
LOOK = ('Her eyes look {0} while her head stays still: in both eyes the iris sits in the {1} corner and the white shows '
        'only on the {2} side of the iris.')
PHOTO = (4, 11, 31, 33, 35, 37, 38, 39, 43, 47, 55, 56)
REAL = ('It is a real photograph, not a drawing and not an airbrush painting: natural skin with fine pores and small '
        'irregularities, soft photographic light and shade, thin real hair strands, no drawn outlines, no thick lashes, '
        'no gloss, natural muted rose lips, light golden blonde hair, no dark eye make-up. ')
# From frame 16 on the enlarged originals show some gazes wrongly; the directions are those of the MM6 pictures.
EXPRESSION = {
    2: 'She grimaces with a frown, lips parted over clenched teeth.',
    3: 'She frowns with lowered eyebrows, mouth closed.',
    4: 'Her head is tilted and bowed to the side. ' + SHUT,
    5: 'She is startled: eyes wide open, mouth wide open in a round O.',
    6: 'She smiles broadly with visible upper teeth, eyes open, head slightly tilted.',
    7: 'Her head is tilted, she rolls her eyes up to the right, her mouth is open with the tongue out.',
    8: ('She is poisoned: her pale skin has a soft yellowish olive green tint, paler and less green than in image 1, '
        'with natural soft shading and pale lips; the hair stays warm light blonde, the beads blue. ' + SHUT),
    9: ('She is ill: pale pink skin with many small red spots on the face, which all stay; she frowns, her mouth is '
        'wide open. The narrow neck ends exactly where it ends in image 1: no shoulders, no chest, only grey below it.'),
    10: 'She is surprised: eyebrows raised, eyes wide open, lips slightly parted.',
    11: 'Her head is bowed to the side, a large purple bruise around the eye on the right stays. ' + SHUT,
    13: SHUT + ' Mouth closed, calm.',
    14: 'She looks worried: inner eyebrows raised, mouth closed.',
    16: LOOK.format('sideways to the right edge of the picture', 'right', 'left'),
    17: ('She looks up at the ceiling without moving her head: in both eyes the iris is at the top, half hidden under '
         'the upper lid, with much white below it.'),
    18: LOOK.format('sideways to the right edge of the picture', 'right', 'left'),
    19: LOOK.format('sideways to the left edge of the picture', 'left', 'right'),
    20: ('She looks down without moving her head: the upper lids are lowered, in both eyes the iris is at the bottom, '
         'resting on the lower lid, with white above it.'),
    21: 'A slight closed-mouth smile.',
    22: 'Her mouth is wide open as if speaking.',
    23: 'Her lips are parted as if speaking.',
    24: 'Her lips form a small round O.',
    25: 'Her head is turned to the left side of the picture.',
    26: 'Her head is turned to the right side of the picture.',
    27: 'Her head is turned to the left side of the picture.',
    28: 'Her head is turned to the right side of the picture.',
    29: 'Her head is turned to the left side of the picture.',
    30: ('Her head is tilted back exactly as in image 1, seen slightly from below: '
         'nostrils and underside of the chin show.'),
    31: 'She stares straight at the viewer with open eyes, the frowning eyebrows low over them, mouth closed.',
    32: 'Her chin is raised, her eyes look up.',
    33: 'She stares straight at the viewer with open eyes, the frowning eyebrows low over them, mouth closed.',
    34: 'She is startled: eyes wide open, mouth open in a round O, head tilted.',
    35: 'Her head is thrown back, eyebrows raised, mouth wide open.',
    36: 'Only the upper half of her face is in the picture, cut off below the nose; the rest stays empty grey.',
    37: 'Her head is thrown back and tilted, she suffers: narrow eyes, mouth open.',
    38: 'Her head is thrown back and tilted, eyes almost closed to thin slits, mouth open.',
    39: 'Her head is thrown back and tilted, mouth slightly open. ' + SHUT,
    40: 'She smiles with closed lips.',
    41: 'She smiles with visible upper teeth.',
    42: 'She frowns angrily, mouth closed.',
    43: 'She frowns angrily with lowered head, mouth closed.',
    44: 'She is amazed, her lips form a round O.',
    45: 'Her head is tilted, she smirks with closed lips.',
    46: 'Her head is tilted, eyebrows slightly raised, a slight closed-mouth smile.',
    47: 'She is sad and close to tears: inner eyebrows raised, corners of the mouth turned down.',
    48: 'A slight closed-mouth smile.',
    49: 'She cries out: mouth wide open with visible teeth. ' + SHUT,
    50: 'She is delighted and amazed: eyes wide open, mouth very wide open.',
    51: 'She narrows her eyes sceptically, mouth closed.',
    52: 'She looks sceptical, one corner of the mouth drawn, mouth closed.',
    53: 'She clenches her visible teeth in effort, the eyes squeezed to slits.',
    54: 'She clenches her visible teeth in effort, the eyes squeezed to slits; her skin is flushed pink and stays so.',
    55: 'Her head is thrown back, she laughs loudly with open mouth. ' + SHUT,
    56: 'Her head is thrown back, she screams with wide open mouth.',
}


def main():
    args = sys.argv[1:]
    options = {}
    for flag, value in (('--seed', '2'), ('--denoise', '0.85')):
        if flag in args:
            i = args.index(flag)
            value = args[i + 1]
            del args[i:i + 2]
        options[flag] = value
    out = Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    base = Path('prompts/girld_face_soft.txt').read_text(encoding='utf-8')
    for i in [int(v) for v in args[1:]] or [v for v in range(2, 57) if v != 12]:
        same = 'the same expression with the same eyebrows, eyelids, direction of the gaze and mouth as in image 1'
        text = base.replace('the same calm serious expression', same).replace('nose and mouth shape', 'nose')
        if i in EXPRESSION:
            text = text.replace('Only refresh the skin', EXPRESSION[i] + ' Only refresh the skin')
        if i in range(16, 21):
            text = text.replace(', direction of the gaze', '')
        if i in (8, 9, 11):
            text = text.replace('light warm peach tone, ', '').replace('no red blotches, ', '')
        source, seed, denoise = 'in', options['--seed'], options['--denoise']
        if i in PHOTO:
            text = text.replace('a painted fantasy role-playing game portrait', 'a photographic portrait')
            text = text.replace('Crisp detail', REAL + 'Crisp detail')
            source, seed, denoise = 'n', '1', '0.82'
        prompt = out / f'p{i:02}.txt'
        prompt.write_text(text, encoding='utf-8')
        subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', prompt,
                        f'work/girld_face/{source}{i:02}.png', '--seed', seed, '--denoise', denoise], check=True)


if __name__ == '__main__':
    main()
