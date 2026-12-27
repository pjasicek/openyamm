"""game_sheets.py <project> <run>: sheets of the in-game pictures into review/stopB/."""
import os, sys
from PIL import Image
P, n = sys.argv[1:]; R = f'{P}/review/ingame/'; D = P + '/review/stopB'; os.makedirs(D, exist_ok=True)
g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k)) if os.path.isdir(R + a) else []
def sheet(im, cols, name, size=None):
    if not im: return print('nothing for', name)
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{D}/{name}.png')
def safe(f):
    try: f()
    except Exception as e: print('sheet skipped', repr(e)[:160])
B = (0, 230, 1600, 900)
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): safe(lambda: sheet([g(n, f), g('old', f)], 1, 'game_' + o))
safe(lambda: sheet([g(a, x).crop((400, 100, 1200, 900)) for a in (n + '_face', 'old_face') for x in ls(a)[:3]], 3, 'game_faces'))
safe(lambda: sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'game_look'))
for k in ('attack', 'cast'): safe(lambda: sheet([g(f'{n}_{k}', x).crop((160, 180, 1440, 900)) for x in ls(f'{n}_{k}', 'clip')[:16]], 4, 'game_' + k, (640, 360)))
safe(lambda: sheet([g(n + '_fight', x) for x in ls(n + '_fight', 'fight')[:8] + ls(n + '_fight', 'death')[:8]], 4, 'game_fight', (800, 450)))
safe(lambda: sheet([g(a, '01-close.png').crop(B) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'game_lods'))
safe(lambda: sheet([g(a, '02-near.png').crop((400, 300, 1200, 640)) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 2, 'game_lods_near'))
safe(lambda: sheet([g(a, '01-close.png').crop(B) for a in (n + '_back', n + '_lod2b', 'old_back')], 1, 'game_back'))
safe(lambda: sheet([g(a, x) for a in (n + '_corpse', 'old_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'game_dead'))
safe(lambda: sheet([g(f'{n}_{k}', x).crop((160, 180, 1440, 900)) for k in ('walk2', 'jog', 'sprint') for x in ls(f'{n}_{k}', 'clip')[2:6]], 4, 'game_gaits', (640, 360)))
safe(lambda: sheet([g(n + '_chase', x).crop((300, 200, 1300, 762)) for x in ls(n + '_chase', 'chase')[4:36:2]], 4, 'game_chase', (640, 360)))
