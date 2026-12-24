"""budgets.py: part budgets of the two candidates for the far levels -> work/reduce/<a|b>/budget.json (read by scripts/lods.py through LOD_BUDGET). Head, hands and buckle lose least; flat cloth and boots most."""
import json
from pathlib import Path
P = Path(__file__).resolve().parents[2]; two = {'Eye', 'Temple', 'Strand', 'ScarfTail', 'Lapel', 'Tail', 'Cuff', 'Shoe', 'Strap', 'ShoeBuckle', 'Sole', 'Heel'}
B = {1: dict(Head=(1020, 900), Hair=(390, 340), Temple=(26, 24), Strand=(30, 28), Bandanna=(190, 165), **{'Bandanna.lining': (36, 34)}, ScarfKnot=(26, 22), ScarfTail=(30, 26), **{'Arm.R': (370, 340), 'Arm.L': (86, 76)}, Glove=(268, 240), GloveCuff=(86, 74), GloveStrap=(30, 28), Vest=(320, 280), **{'Vest.lining': (112, 98)}, Placket=(10, 10),
             Lapel=(32, 28), Collar=(70, 60), Midriff=(28, 24), Sash=(112, 98), Knot=(26, 22), Tail=(42, 36), Belt=(62, 54), Buckle=(44, 40), Trousers=(380, 330), Cuff=(82, 72), Shoe=(126, 110), Strap=(26, 24), Sole=(34, 30), Heel=(16, 14)),
     2: dict(Head=(340, 290), Hair=(170, 145), Strand=(12, 10), Bandanna=(86, 74), ScarfKnot=(12, 10), ScarfTail=(14, 12), **{'Arm.R': (84, 72), 'Arm.L': (34, 30)}, Mitt=(46, 40), Thumb=(18, 16), Glove=(28, 24), GloveCuff=(38, 32), Vest=(168, 144), Lapel=(16, 14), Collar=(36, 30), Midriff=(12, 10), Sash=(62, 52), Knot=(12, 10), Tail=(18, 16), Belt=(34, 30), Trousers=(180, 154), Cuff=(38, 34), Shoe=(56, 48), Sole=(18, 16), Heel=(8, 8)),
     3: dict(Head=(215, 175), Hair=(90, 76), Bandanna=(48, 40), ScarfKnot=(8, 6), ScarfTail=(6, 6), **{'Arm.R': (44, 38), 'Arm.L': (20, 18)}, Mitt=(20, 16), Thumb=(8, 8), Glove=(12, 12), GloveCuff=(20, 18), Vest=(84, 72), Lapel=(8, 6), Collar=(20, 16), Midriff=(8, 6), Sash=(30, 24), Tail=(10, 8), Belt=(20, 16), Trousers=(112, 92), Cuff=(22, 18), Shoe=(30, 26))}
for i, n in enumerate('ab'):
    o = P / 'work/reduce' / n; o.mkdir(parents=True, exist_ok=True); r = {}
    for l, q in B.items(): r[l] = {k: v for p, c in q.items() for k, v in ({f'{p}.L': c[i], f'{p}.R': c[i]} if p in two else {p: c[i]}).items()}
    (o / 'budget.json').write_text(json.dumps(r))
