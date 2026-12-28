"""gamelum.py: mean colour and luma of the large areas in the game pictures (01-close.png): original sprite, installed model, candidate; same place and light. An area counts only pixels that differ from the picture's empty stand by eye-set boxes."""
import sys, numpy as np; from pathlib import Path; from PIL import Image
R = Path(__file__).resolve().parents[2] / 'review/claude/stopE/game'; L = np.array([.2126, .7152, .0722])
BOX = {'day': {'skin, belly': (770, 480, 840, 545), 'skin, chest': (765, 425, 850, 465), 'cloth b (grey), thighs': (750, 600, 790, 690), 'cloth a (brown), thighs': (1215, 600, 1245, 690), 'cloth c (black), thighs': (300, 600, 335, 690), 'shin flesh': (728, 740, 765, 780), 'face': (780, 355, 822, 400)}}
BOX['dungeon'] = {k: (a, b - 38, c, d - 38) for k, (a, b, c, d) in BOX['day'].items()}; BOX['dungeon']['face'] = (780, 312, 822, 357)
for w in ('day', 'dungeon'):
    I = {n: np.asarray(Image.open(R / (w + s) / '01-close.png').convert('RGB')).astype(float) for n, s in (('sprite', '_sprite'), ('installed', '_before'), ('new', '')) if (R / (w + s) / '01-close.png').exists()}
    print(w)
    for k, (a, b, c, d) in BOX[w].items(): print(f'  {k:26s}', '   '.join(f'{n} {(q := i[b:d, a:c].reshape(-1, 3)).mean(0).round().astype(int)} luma {(q @ L).mean():.0f} sd {(q @ L).std() / (q @ L).mean():.2f}' for n, i in I.items()))
