import statistics
import sys

# Columns after the "Spl,Mas,Skil" pairs: Fire Air Water Earth Mind Spirit Body Light Dark Phys.
NAMES = ['Fire', 'Air', 'Water', 'Earth', 'Mind', 'Spirit', 'Body', 'Light', 'Dark', 'Phys']
IMM = 200  # MAW's cap (divide by 4); Standard treats Imm as full immunity.


def value(text):
    text = text.strip()
    if text.lower().startswith('imm'):
        return None
    try:
        return int(text)
    except ValueError:
        return 0


def standard_share(res):
    """Average damage kept under Standard's halving rolls."""
    if res is None:
        return 0.0
    if res <= 0:
        return 1.0
    halve = res / (res + 30)
    reach, share = 1.0, 0.0
    for k in range(4):
        share += reach * (1 - halve) / (1 << k)
        reach *= halve
    return share + reach / 16


def maw_share(res):
    res = IMM if res is None else min(res, 200)
    return 1 / 2 ** (res / 100)


rows = []
header = None
for line in open(sys.argv[1], encoding='latin-1'):
    cols = line.rstrip('\n').split('\t')
    if header is None and 'Fire' in cols and 'Phys' in cols:
        header = cols
        start = cols.index('Fire')
        continue
    if header is None or not cols[0].strip().isdigit() or len(cols) < start + 10:
        continue
    rows.append([value(c) for c in cols[start:start + 10]])

print(f'{len(rows)} monsters')


def avg_res(r, idx):
    vals = [IMM if r[i] is None else r[i] for i in idx]
    return sum(vals) / len(vals)


options = {
    'Fire alone': lambda r: r[0],
    'Light alone': lambda r: r[7],
    'avg 4 elements': lambda r: avg_res(r, range(4)),
    'avg 9 magic (no Phys)': lambda r: avg_res(r, range(9)),
    'avg all 10': lambda r: avg_res(r, range(10)),
    'lowest of 9 magic': lambda r: min(IMM if r[i] is None else r[i] for i in range(9)),
}
print(f"{'rule':<24}{'Std kept':>10}{'MAW kept':>10}{'Std immune':>12}{'res>=50':>9}")
for name, fn in options.items():
    res = [fn(r) for r in rows]
    std = statistics.mean(standard_share(x) for x in res)
    maw = statistics.mean(maw_share(x) for x in res)
    immune = sum(1 for x in res if x is None) / len(res)
    high = sum(1 for x in res if x is None or x >= 50) / len(res)
    print(f'{name:<24}{std:>10.3f}{maw:>10.3f}{immune:>12.1%}{high:>9.1%}')
